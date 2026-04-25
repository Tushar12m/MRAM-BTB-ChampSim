import csv, math, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from collections import defaultdict

# ── Data loading ──────────────────────────────────────────────
def read_csv(path):
    """
    Reads a summary CSV into a nested dict:
      data[set_size]['mpki']     = list of all trace MPKI values
      data[set_size]['accuracy'] = list of all trace accuracy values
      data[set_size]['ipc']      = list of all trace IPC values
      data[set_size]['latency']  = list of all latency values (should all be same)
    Skips rows with zero or missing values.
    """
    data = defaultdict(lambda: {
        'mpki':[], 'accuracy':[], 'ipc':[], 'latency':[]
    })
    with open(path) as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                s   = int(row['set_size'])
                m   = float(row['mpki'])
                a   = float(row['accuracy'])
                i   = float(row['ipc'])
                lat = float(row.get('write_latency', 0) or 0)
                # Only include rows with valid positive values
                if m > 0 and a > 0 and i > 0:
                    data[s]['mpki'].append(m)
                    data[s]['accuracy'].append(a)
                    data[s]['ipc'].append(i)
                    if lat > 0:
                        data[s]['latency'].append(lat)
            except (ValueError, KeyError):
                continue
    return data

def geomean(data):
    """
    Computes geometric mean of MPKI, Accuracy, IPC per set size.
    Geometric mean = exp(mean(log(values)))
    Used because it treats all workloads equally regardless of scale.
    Returns parallel lists: set_sizes, gm_mpki, gm_accuracy, gm_ipc
    """
    sets = sorted(data.keys())
    gm_m, gm_a, gm_i = [], [], []
    for s in sets:
        for lst, gm in [(data[s]['mpki'],     gm_m),
                        (data[s]['accuracy'],  gm_a),
                        (data[s]['ipc'],       gm_i)]:
            n = len(lst)
            if n > 0:
                gm.append(math.exp(sum(math.log(v) for v in lst) / n))
            else:
                gm.append(0)
    return sets, gm_m, gm_a, gm_i

def get_latency_map(data):
    """
    Returns {set_size: latency} by averaging latency values per set size.
    Should always be exact (e.g. all 35 traces for sets=512 have latency=3).
    """
    lat_map = {}
    for s in sorted(data.keys()):
        lats = data[s]['latency']
        if lats:
            lat_map[s] = round(sum(lats) / len(lats))
    return lat_map

def nice_ylim(ax, *ydata_lists, pad=0.22):
    """
    Sets y-axis from 0 to max_value + padding.
    pad=0.22 means 22% extra space at top for annotations.
    Without this, annotations go outside the plot area.
    """
    all_vals = [v for yd in ydata_lists for v in yd if v > 0]
    if all_vals:
        ax.set_ylim(0, max(all_vals) * (1 + pad))

def style_axes(ax, x_ticks):
    """Apply consistent axis styling to every plot."""
    ax.set_xscale('log', base=2)
    # Log base-2 scale because set sizes double each step
    ax.set_xticks(x_ticks)
    ax.set_xticklabels([str(s) for s in x_ticks], fontsize=10)
    ax.set_xlabel('Number of Sets (Log₂ Scale)', fontsize=12)
    ax.grid(True, linestyle='--', alpha=0.6)
    ax.legend(fontsize=10, loc='best')

def annotate_points(ax, xs, ys, color, lat_map=None, oy=12, ox=0):
    """
    Annotate each data point with its value.
    If lat_map is provided, also shows the write latency below the value.
    oy, ox = y and x offset in points from the data coordinate.
    """
    for x, y in zip(xs, ys):
        label = f'{y:.3f}'
        if lat_map and x in lat_map:
            label += f'\n(+{lat_map[x]}cyc)'
        ax.annotate(
            label, (x, y),
            textcoords='offset points',
            xytext=(ox, oy),
            ha='center', fontsize=7,
            fontweight='bold', color=color
        )

# ── Load both datasets ────────────────────────────────────────
print("Loading CSVs...")

mram_path = os.path.expanduser('~/mram_varlat_summary.csv')
sram_path = os.path.expanduser('~/sram_varlat_summary.csv')

mram_data = read_csv(mram_path)
sram_data = read_csv(sram_path)

# Compute geometric means
ms, mm, ma, mi = geomean(mram_data)  # MRAM: 512,1024,2048,4096
ss, sm, sa, si = geomean(sram_data)  # SRAM: 512,1024,2048,4096

# Get latency maps for annotation
mram_lat = get_latency_map(mram_data)  # {512:3, 1024:4, 2048:5, 4096:6}
sram_lat = get_latency_map(sram_data)  # {512:1, 1024:2, 2048:3, 4096:4}

print(f"MRAM set sizes: {ms}")
print(f"SRAM set sizes: {ss}")
print(f"MRAM latencies: {mram_lat}")
print(f"SRAM latencies: {sram_lat}")

# Print full comparison table
print(f"\n{'Sets':>6} | {'SRAM lat':>9} | {'MRAM lat':>9} | "
      f"{'SRAM IPC':>9} | {'MRAM IPC':>9} | "
      f"{'SRAM MPKI':>10} | {'MRAM MPKI':>10}")
print("─" * 82)
for s in ms:
    if s in ss:
        si_i = ss.index(s)
        mi_i = ms.index(s)
        print(f"{s:>6} | "
              f"+{sram_lat.get(s,'?'):>8} | "
              f"+{mram_lat.get(s,'?'):>8} | "
              f"{si[si_i]:>9.4f} | "
              f"{mi[mi_i]:>9.4f} | "
              f"{sm[si_i]:>10.4f} | "
              f"{mm[mi_i]:>10.4f}")

# Labels used in legend
slbl = 'SRAM Conv-BTB (8 ways, +1/+2/+3/+4 cycles)'
mlbl = 'MRAM SLC Conv-BTB (8 ways, +3/+4/+5/+6 cycles)'

out_dir = os.path.expanduser('~/')

# ================================================================
# PLOTS 1-3: MRAM Variable Latency ONLY (512-4096)
# Shows how MRAM performs as set size increases with increasing latency
# ================================================================
mram_standalone = [
    (mm, 'GeoMean MPKI (Lower is Better)',
     'r-o', 'varlat_plot1_mram_mpki.png'),
    (ma, 'GeoMean Accuracy % (Higher is Better)',
     'r-s', 'varlat_plot2_mram_acc.png'),
    (mi, 'GeoMean IPC (Higher is Better)',
     'r-^', 'varlat_plot3_mram_ipc.png'),
]

for ydata, ylabel, style, fname in mram_standalone:
    fig, ax = plt.subplots(figsize=(10, 6))

    ax.plot(ms, ydata, style,
            lw=2.5, ms=9, mfc='white', mew=2.5, label=mlbl)

    # Annotate with value AND latency for this set size
    annotate_points(ax, ms, ydata, 'red', lat_map=mram_lat, oy=14, ox=0)

    style_axes(ax, ms)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_title(
        f'MRAM SLC Variable Latency Conv-BTB: {ylabel}\n'
        f'512→+3, 1024→+4, 2048→+5, 4096→+6 cycles | 35 server workloads',
        fontsize=11)
    nice_ylim(ax, ydata)

    plt.tight_layout()
    out = os.path.join(out_dir, fname)
    plt.savefig(out, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✓ {fname}")

# ================================================================
# PLOTS 4-6: SRAM vs MRAM Comparison (512-4096, both variable latency)
# Both lines on same axes — shows the IPC gap and MPKI similarity
# ================================================================
compare_metrics = [
    (sm, mm, 'GeoMean MPKI (Lower is Better)',
     'varlat_plot4_compare_mpki.png'),
    (sa, ma, 'GeoMean Accuracy % (Higher is Better)',
     'varlat_plot5_compare_acc.png'),
    (si, mi, 'GeoMean IPC (Higher is Better)',
     'varlat_plot6_compare_ipc.png'),
]

for sy, my, ylabel, fname in compare_metrics:
    all_ticks = sorted(set(list(ss) + list(ms)))
    # Union of both set size lists for x-axis ticks
    # Both are [512,1024,2048,4096] so this equals either

    fig, ax = plt.subplots(figsize=(12, 7))

    ax.plot(ss, sy, 'b-s',
            lw=2.5, ms=9, mfc='white', mew=2.5, label=slbl)
    ax.plot(ms, my, 'r-o',
            lw=2.5, ms=9, mfc='white', mew=2.5, label=mlbl)

    # SRAM annotations: upper-left with latency shown
    annotate_points(ax, ss, sy, 'blue', lat_map=sram_lat, oy=14, ox=-10)
    # MRAM annotations: lower-right with latency shown
    annotate_points(ax, ms, my, 'red', lat_map=mram_lat, oy=-22, ox=10)

    style_axes(ax, all_ticks)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_title(
        f'SRAM vs MRAM SLC Variable Latency: {ylabel}\n'
        f'SRAM +1/+2/+3/+4 | MRAM +3/+4/+5/+6 | 35 server workloads | GeoMean',
        fontsize=11)
    nice_ylim(ax, sy, my)

    plt.tight_layout()
    out = os.path.join(out_dir, fname)
    plt.savefig(out, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✓ {fname}")

# ================================================================
# PLOTS 7-9: SRAM Variable Latency ONLY (512-4096)
# Shows SRAM standalone behavior with increasing latency
# ================================================================
sram_standalone = [
    (sm, 'GeoMean MPKI (Lower is Better)',
     'b-s', 'varlat_plot7_sram_mpki.png'),
    (sa, 'GeoMean Accuracy % (Higher is Better)',
     'b-o', 'varlat_plot8_sram_acc.png'),
    (si, 'GeoMean IPC (Higher is Better)',
     'b-^', 'varlat_plot9_sram_ipc.png'),
]

for ydata, ylabel, style, fname in sram_standalone:
    fig, ax = plt.subplots(figsize=(10, 6))

    ax.plot(ss, ydata, style,
            lw=2.5, ms=9, mfc='white', mew=2.5, label=slbl)

    annotate_points(ax, ss, ydata, 'blue', lat_map=sram_lat, oy=14, ox=0)

    style_axes(ax, ss)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_title(
        f'SRAM Variable Latency Conv-BTB: {ylabel}\n'
        f'512→+1, 1024→+2, 2048→+3, 4096→+4 cycles | 35 server workloads',
        fontsize=11)
    nice_ylim(ax, ydata)

    plt.tight_layout()
    out = os.path.join(out_dir, fname)
    plt.savefig(out, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✓ {fname}")

# ================================================================
# PLOTS 10-12: SRAM vs MRAM with fixed 8-way SRAM as baseline
# Compares variable latency experiments against the non-penalized SRAM
# This shows the TOTAL cost of adding variable latency
# ================================================================
# Load the fixed 8-way SRAM results (Task 1 redo — no write penalty)
baseline_path = os.path.expanduser('~/sram8way_summary.csv')
if os.path.exists(baseline_path):
    baseline_data = read_csv(baseline_path)
    # Filter baseline to only the set sizes we have variable latency for
    baseline_filtered = {
        s: baseline_data[s]
        for s in [512, 1024, 2048, 4096]
        if s in baseline_data
    }
    bs, bm, ba, bi = geomean(baseline_filtered)

    baseline_metrics = [
        (bm, sm, mm, 'GeoMean MPKI (Lower is Better)',
         'varlat_plot10_baseline_vs_sram_vs_mram_mpki.png'),
        (ba, sa, ma, 'GeoMean Accuracy % (Higher is Better)',
         'varlat_plot11_baseline_vs_sram_vs_mram_acc.png'),
        (bi, si, mi, 'GeoMean IPC (Higher is Better)',
         'varlat_plot12_baseline_vs_sram_vs_mram_ipc.png'),
    ]

    blbl = 'SRAM Conv-BTB (8 ways, no write penalty — Task 1 baseline)'

    for by, sy, my, ylabel, fname in baseline_metrics:
        all_ticks = sorted(set(list(bs) + list(ss) + list(ms)))
        fig, ax = plt.subplots(figsize=(13, 7))

        # Three lines: baseline (green), SRAM variable (blue), MRAM variable (red)
        ax.plot(bs, by, 'g-D',
                lw=2.5, ms=9, mfc='white', mew=2.5, label=blbl)
        ax.plot(ss, sy, 'b-s',
                lw=2.5, ms=9, mfc='white', mew=2.5, label=slbl)
        ax.plot(ms, my, 'r-o',
                lw=2.5, ms=9, mfc='white', mew=2.5, label=mlbl)

        # Annotate all three lines
        for x, y in zip(bs, by):
            ax.annotate(f'{y:.3f}', (x, y),
                        textcoords='offset points', xytext=(0, 14),
                        ha='center', fontsize=7, color='green', fontweight='bold')
        annotate_points(ax, ss, sy, 'blue', lat_map=sram_lat, oy=-22, ox=-8)
        annotate_points(ax, ms, my, 'red', lat_map=mram_lat, oy=-36, ox=8)

        style_axes(ax, all_ticks)
        ax.set_ylabel(ylabel, fontsize=12)
        ax.set_title(
            f'Baseline SRAM vs Variable-Latency SRAM vs MRAM: {ylabel}\n'
            f'512–4096 sets | 35 server workloads | GeoMean',
            fontsize=11)
        nice_ylim(ax, by, sy, my)

        plt.tight_layout()
        out = os.path.join(out_dir, fname)
        plt.savefig(out, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"✓ {fname}")
else:
    print("  Skipping plots 10-12: sram8way_summary.csv not found")

print("\n" + "="*60)
print("ALL PLOTS SAVED!")
print("="*60)
print("\nPlot 1-3:  MRAM variable latency standalone (512-4096)")
print("           Each point annotated with value + write latency")
print("Plot 4-6:  SRAM vs MRAM comparison (both variable latency)")
print("           Shows IPC gap caused by higher MRAM write penalty")
print("Plot 7-9:  SRAM variable latency standalone (512-4096)")
print("Plot 10-12: 3-way comparison: baseline SRAM + variable SRAM + variable MRAM")
print(f"\nWindows path: \\\\wsl$\\Ubuntu\\home\\tusha\\")
