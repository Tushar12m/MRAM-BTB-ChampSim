import csv, math, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from collections import defaultdict

# ── Data loading ──────────────────────────────────────────────
def read_csv(path):
    data = defaultdict(lambda: {'mpki':[], 'accuracy':[], 'ipc':[]})
    with open(path) as f:
        for row in csv.DictReader(f):
            try:
                s = int(row['set_size'])
                m = float(row['mpki'])
                a = float(row['accuracy'])
                i = float(row['ipc'])
                if m > 0 and a > 0 and i > 0:
                    data[s]['mpki'].append(m)
                    data[s]['accuracy'].append(a)
                    data[s]['ipc'].append(i)
            except:
                continue
    return data

def geomean(data):
    sets   = sorted(data.keys())
    gm_m, gm_a, gm_i = [], [], []
    for s in sets:
        for lst, gm in [(data[s]['mpki'],     gm_m),
                        (data[s]['accuracy'],  gm_a),
                        (data[s]['ipc'],       gm_i)]:
            n = len(lst)
            gm.append(math.exp(sum(math.log(v) for v in lst)/n) if n else 0)
    return sets, gm_m, gm_a, gm_i

# ── Load both CSVs ────────────────────────────────────────────
sram_path = os.path.expanduser('~/sram8way_summary.csv')
mram_path = os.path.expanduser('~/mram_summary.csv')

sram_data = read_csv(sram_path)
mram_data = read_csv(mram_path)

ss, sm, sa, si = geomean(sram_data)
ms, mm, ma, mi = geomean(mram_data)

# Critical check — MRAM must only have 512,1024,2048,4096
print(f"SRAM set sizes: {ss}")
print(f"MRAM set sizes: {ms}")

if any(s < 512 for s in ms):
    print("ERROR: MRAM data contains set sizes below 512!")
    print("Re-run extract_mram_results.sh to fix the CSV")
    import sys; sys.exit(1)

print("✓ MRAM set sizes are correct (512+)")

# Print comparison table for the overlapping range
print(f"\n{'Sets':>6} | {'SRAM MPKI':>10} | {'MRAM MPKI':>10} | "
      f"{'SRAM IPC':>9} | {'MRAM IPC':>9} | {'SRAM Acc':>9} | {'MRAM Acc':>9}")
print("─"*75)
for s in ms:
    if s in ss:
        i = ss.index(s)
        j = ms.index(s)
        print(f"{s:>6} | {sm[i]:>10.4f} | {mm[j]:>10.4f} | "
              f"{si[i]:>9.4f} | {mi[j]:>9.4f} | "
              f"{sa[i]:>8.3f}% | {ma[j]:>8.3f}%")

# ── Axis limit helper ─────────────────────────────────────────
def nice_ylim(ax, values_list, pad_frac=0.15):
    """
    Set y-axis limits with padding so annotations never go outside.
    pad_frac: fraction of data range to add as top padding
    """
    all_vals = [v for vals in values_list for v in vals if v > 0]
    if not all_vals:
        return
    ymin = 0  # always start from 0
    ymax = max(all_vals)
    pad  = ymax * pad_frac  # add 15% padding at top for annotations
    ax.set_ylim(ymin, ymax + pad)

def style_ax(ax, x_ticks):
    """Apply consistent styling to all axes"""
    ax.set_xscale('log', base=2)
    ax.set_xticks(x_ticks)
    ax.set_xticklabels([str(s) for s in x_ticks], fontsize=10)
    ax.set_xlabel('Number of Sets (Log₂ Scale)', fontsize=12)
    ax.grid(True, linestyle='--', alpha=0.6)
    ax.legend(fontsize=10, loc='best')

def annotate_line(ax, xvals, yvals, color, offset_y=10, offset_x=0):
    """Add value labels on each data point"""
    for x, y in zip(xvals, yvals):
        ax.annotate(
            f'{y:.3f}',
            xy=(x, y),
            xytext=(offset_x, offset_y),
            textcoords='offset points',
            ha='center', fontsize=8,
            fontweight='bold', color=color
        )

slbl = 'SRAM Conv-BTB (8 ways, no write penalty)'
mlbl = 'MRAM Conv-BTB (8 ways, +3 cycle write latency)'

# ================================================================
# PLOTS 1-3: MRAM only (512-4096)
# ================================================================
mram_only = [
    (mm, 'GeoMean MPKI (Lower is Better)',
     'r-o', 'plot1_mram_only_mpki.png'),
    (ma, 'GeoMean Accuracy % (Higher is Better)',
     'r-s', 'plot2_mram_only_acc.png'),
    (mi, 'GeoMean IPC (Higher is Better)',
     'r-^', 'plot3_mram_only_ipc.png'),
]

for ydata, ylabel, style, fname in mram_only:
    fig, ax = plt.subplots(figsize=(10, 6))

    ax.plot(ms, ydata, style,
            lw=2.5, ms=9, mfc='white', mew=2.5, label=mlbl)
    annotate_line(ax, ms, ydata, 'red', offset_y=12)

    style_ax(ax, ms)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_title(
        f'MRAM Conv-BTB: {ylabel}\n'
        f'Sets 512–4096 | 35 server workloads | '
        f'+3 cycle write latency | 8 ways',
        fontsize=11)
    nice_ylim(ax, [ydata], pad_frac=0.20)

    plt.tight_layout()
    out = os.path.expanduser(f'~/{fname}')
    plt.savefig(out, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✓ {fname}")

# ================================================================
# PLOTS 4-6: SRAM (64-4096) vs MRAM (512-4096)
# Full SRAM curve overlaid with MRAM starting at 512
# ================================================================
compare_full = [
    (sm, mm, 'GeoMean MPKI (Lower is Better)',
     'plot4_sram64to4096_vs_mram512to4096_mpki.png'),
    (sa, ma, 'GeoMean Accuracy % (Higher is Better)',
     'plot5_sram64to4096_vs_mram512to4096_acc.png'),
    (si, mi, 'GeoMean IPC (Higher is Better)',
     'plot6_sram64to4096_vs_mram512to4096_ipc.png'),
]

for sy, my, ylabel, fname in compare_full:
    # All x ticks = union of SRAM and MRAM set sizes
    all_ticks = sorted(set(ss + ms))

    fig, ax = plt.subplots(figsize=(13, 7))

    ax.plot(ss, sy, 'b-s',
            lw=2.5, ms=9, mfc='white', mew=2.5, label=slbl)
    ax.plot(ms, my, 'r-o',
            lw=2.5, ms=9, mfc='white', mew=2.5, label=mlbl)

    # Annotate SRAM: labels above-left to avoid MRAM overlap
    annotate_line(ax, ss, sy, 'blue', offset_y=12, offset_x=-6)
    # Annotate MRAM: labels below-right
    annotate_line(ax, ms, my, 'red',  offset_y=-18, offset_x=6)

    style_ax(ax, all_ticks)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_title(
        f'SRAM (sets 64–4096) vs MRAM (sets 512–4096): {ylabel}\n'
        f'Both 8 ways | 35 server workloads | Geometric Mean',
        fontsize=11)
    nice_ylim(ax, [sy, my], pad_frac=0.22)

    plt.tight_layout()
    out = os.path.expanduser(f'~/{fname}')
    plt.savefig(out, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✓ {fname}")

# ================================================================
# PLOTS 7-9: SRAM (512-4096) vs MRAM (512-4096)
# Same range for fairest direct comparison
# ================================================================

# Filter SRAM to only 512+ set sizes
sram_512_sets = [s for s in ss if s >= 512]
sram_512_mpki = [sm[ss.index(s)] for s in sram_512_sets]
sram_512_acc  = [sa[ss.index(s)] for s in sram_512_sets]
sram_512_ipc  = [si[ss.index(s)] for s in sram_512_sets]

# Verify MRAM set sizes match
assert sram_512_sets == list(ms), \
    f"Set size mismatch: SRAM {sram_512_sets} vs MRAM {ms}"

compare_512 = [
    (sram_512_mpki, mm, 'GeoMean MPKI (Lower is Better)',
     'plot7_sram512to4096_vs_mram512to4096_mpki.png'),
    (sram_512_acc,  ma, 'GeoMean Accuracy % (Higher is Better)',
     'plot8_sram512to4096_vs_mram512to4096_acc.png'),
    (sram_512_ipc,  mi, 'GeoMean IPC (Higher is Better)',
     'plot9_sram512to4096_vs_mram512to4096_ipc.png'),
]

for sy, my, ylabel, fname in compare_512:
    fig, ax = plt.subplots(figsize=(11, 7))

    ax.plot(sram_512_sets, sy, 'b-s',
            lw=2.5, ms=10, mfc='white', mew=2.5, label=slbl)
    ax.plot(ms, my, 'r-o',
            lw=2.5, ms=10, mfc='white', mew=2.5, label=mlbl)

    annotate_line(ax, sram_512_sets, sy, 'blue', offset_y=12, offset_x=-8)
    annotate_line(ax, ms, my, 'red', offset_y=-18, offset_x=8)

    style_ax(ax, sram_512_sets)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_title(
        f'SRAM vs MRAM Conv-BTB (same range 512–4096): {ylabel}\n'
        f'Both 8 ways | 35 server workloads | Geometric Mean | '
        f'Fairest direct comparison',
        fontsize=11)
    nice_ylim(ax, [sy, my], pad_frac=0.22)

    plt.tight_layout()
    out = os.path.expanduser(f'~/{fname}')
    plt.savefig(out, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✓ {fname}")

print("\n" + "="*55)
print("ALL 9 PLOTS SAVED")
print("="*55)
print("\nPlot 1-3:  MRAM standalone (512-4096)")
print("Plot 4-6:  SRAM (64-4096) vs MRAM (512-4096)")
print("Plot 7-9:  SRAM (512-4096) vs MRAM (512-4096)")
print(f"\nWindows: \\\\wsl$\\Ubuntu\\home\\tusha\\")
