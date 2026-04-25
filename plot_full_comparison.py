import csv
import math
import os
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
mram_path = os.path.expanduser('~/mram_full_summary.csv')

print(f"Loading SRAM data from: {sram_path}")
sram_data = read_csv(sram_path)
ss, sm, sa, si = geomean(sram_data)

print(f"Loading MRAM data from: {mram_path}")
mram_data = read_csv(mram_path)
ms, mm, ma, mi = geomean(mram_data)

print(f"SRAM set sizes: {ss}")
print(f"MRAM set sizes: {ms}")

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

# ── Axis and Styling Helpers ──────────────────────────────────
def apply_custom_ylim(ax, ylabel, yvals_list):
    """Applies specific hardcoded limits for clean margins"""
    if 'IPC' in ylabel:
        ax.set_ylim(0, 1.0)
    elif 'Accuracy' in ylabel:
        ax.set_ylim(0, 120)
    else:
        # MPKI can vary, so dynamically add a 25% padding
        all_vals = [v for vals in yvals_list for v in vals if v > 0]
        if all_vals:
            ax.set_ylim(0, max(all_vals) * 1.25)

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

slbl = 'SRAM Conv-BTB (8 ways, baseline)'
mlbl = 'MRAM Conv-BTB (8 ways, +3 cycle write latency)'

# ================================================================
# PLOTS 1-3: MRAM only (64-4096)
# ================================================================
mram_only = [
    (mm, 'GeoMean MPKI (Lower is Better)',        'r-o', 'plot1_mram_full_mpki.png'),
    (ma, 'GeoMean Accuracy % (Higher is Better)', 'r-s', 'plot2_mram_full_acc.png'),
    (mi, 'GeoMean IPC (Higher is Better)',        'r-^', 'plot3_mram_full_ipc.png'),
]

for ydata, ylabel, style, fname in mram_only:
    fig, ax = plt.subplots(figsize=(11, 6))

    ax.plot(ms, ydata, style,
            lw=2.5, ms=9, mfc='white', mew=2.5, label=mlbl)
    annotate_line(ax, ms, ydata, 'red', offset_y=12)

    style_ax(ax, ms)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_title(
        f'MRAM Conv-BTB: {ylabel}\n'
        f'Sets 64–4096 | 35 server workloads | '
        f'+3 cycle write latency | 8 ways',
        fontsize=11)
    
    apply_custom_ylim(ax, ylabel, [ydata])

    plt.tight_layout()
    out = os.path.expanduser(f'~/{fname}')
    plt.savefig(out, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✓ {fname}")

# ================================================================
# PLOTS 4-6: SRAM (64-4096) vs MRAM (64-4096)
# Complete direct comparison
# ================================================================
compare_full = [
    (sm, mm, 'GeoMean MPKI (Lower is Better)',        'plot4_compare_full_mpki.png'),
    (sa, ma, 'GeoMean Accuracy % (Higher is Better)', 'plot5_compare_full_acc.png'),
    (si, mi, 'GeoMean IPC (Higher is Better)',        'plot6_compare_full_ipc.png'),
]

for sy, my, ylabel, fname in compare_full:
    fig, ax = plt.subplots(figsize=(13, 7))

    ax.plot(ss, sy, 'b-s',
            lw=2.5, ms=9, mfc='white', mew=2.5, label=slbl)
    ax.plot(ms, my, 'r-o',
            lw=2.5, ms=9, mfc='white', mew=2.5, label=mlbl)

    # Annotate SRAM: labels above-left
    annotate_line(ax, ss, sy, 'blue', offset_y=12, offset_x=-6)
    # Annotate MRAM: labels below-right
    annotate_line(ax, ms, my, 'red',  offset_y=-18, offset_x=6)

    style_ax(ax, ss)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_title(
        f'SRAM vs MRAM Conv-BTB: {ylabel}\n'
        f'Sets 64–4096 | Both 8 ways | 35 server workloads | Geometric Mean',
        fontsize=11)
        
    apply_custom_ylim(ax, ylabel, [sy, my])

    plt.tight_layout()
    out = os.path.expanduser(f'~/{fname}')
    plt.savefig(out, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✓ {fname}")

print("\n" + "="*55)
print("ALL 6 PLOTS SAVED")
print("="*55)
print("\nPlot 1-3:  MRAM standalone (64-4096)")
print("Plot 4-6:  SRAM vs MRAM Full Comparison (64-4096)")
print(f"\nWindows path: \\\\wsl$\\Ubuntu\\home\\tusha\\")
