import re, os, math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

set_sizes   = [64, 128, 256, 512, 1024, 2048, 4096]
total_conf  = []
avg_per_set = []
max_per_set = []
rdir = os.path.expanduser('~/conflict_results')

print(f"\n{'Sets':>6} | {'Grand Total':>13} | {'Avg/Set':>12} | {'Max/Set':>10}")
print("─" * 55)

for s in set_sizes:
    fname = f'{rdir}/conflicts_{s}sets.txt'
    try:
        with open(fname) as f:
            content = f.read()

        # Extract GRAND_TOTAL
        grand_match = re.search(r'GRAND_TOTAL=(\d+)', content)
        gt = int(grand_match.group(1)) if grand_match else 0

        # Extract avg and max from Partition=0 line
        p0_line = [l for l in content.split('\n') if 'Partition=0' in l]
        if p0_line:
            avg_match = re.search(r'avg_per_set=([\d.]+)', p0_line[0])
            max_match = re.search(r' max=(\d+)', p0_line[0])
            avg = float(avg_match.group(1)) if avg_match else 0
            mx  = int(max_match.group(1)) if max_match else 0
        else:
            avg, mx = 0, 0

        total_conf.append(gt)
        avg_per_set.append(avg)
        max_per_set.append(mx)
        print(f"{s:>6} | {gt:>13,} | {avg:>12.2f} | {mx:>10,}")

    except FileNotFoundError:
        print(f"{s:>6} | FILE NOT FOUND: {fname}")
        total_conf.append(0)
        avg_per_set.append(0)
        max_per_set.append(0)

# ── Plot ──────────────────────────────────────────────────
fig, axes = plt.subplots(1, 3, figsize=(18, 6))
fig.suptitle(
    'Conv-BTB: Conflict Evictions vs Number of Sets\n'
    '(trace: server_001, warmup=50M, simulation=50M instructions)',
    fontsize=13, fontweight='bold'
)

plots = [
    (total_conf,  'red',   'o',
     'Total Evictions Across All Sets',
     'Total Conflicts vs Set Count\n(lower = better)'),
    (avg_per_set, 'blue',  's',
     'Average Conflicts Per Set',
     'Avg Conflicts/Set vs Set Count\n(lower = better)'),
    (max_per_set, 'green', '^',
     'Max Conflicts in Any Single Set',
     'Hottest Set Conflicts vs Set Count\n(lower = better)'),
]

for ax, (y, col, mk, yl, title) in zip(axes, plots):
    ax.plot(set_sizes, y, color=col, marker=mk,
            lw=2.5, ms=9, mfc='white', mew=2.5)
    for x, v in zip(set_sizes, y):
        ax.annotate(f'{v:,.0f}',
                    (x, v),
                    textcoords='offset points',
                    xytext=(0, 12),
                    ha='center', fontsize=8, fontweight='bold')
    ax.set_xscale('log', base=2)
    ax.set_xticks(set_sizes)
    ax.set_xticklabels([str(x) for x in set_sizes], fontsize=9)
    ax.set_xlabel('Number of Sets (Log₂ Scale)', fontsize=11)
    ax.set_ylabel(yl, fontsize=11)
    ax.set_title(title, fontsize=11)
    ax.grid(True, ls='--', alpha=0.6)
    ax.set_ylim(bottom=0)

plt.tight_layout()
out = os.path.expanduser('~/conflict_analysis.png')
plt.savefig(out, dpi=150, bbox_inches='tight')
print(f"\n✓ Plot saved: {out}")
print(f"  Windows path: \\\\wsl$\\Ubuntu\\home\\tusha\\conflict_analysis.png")
