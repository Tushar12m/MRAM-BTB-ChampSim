import csv, math, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from collections import defaultdict

# ── Read CSV ──────────────────────────────────────────────
csv_path = os.path.expanduser('~/convbtb_summary.csv')
data = defaultdict(lambda: {'mpki': [], 'accuracy': [], 'ipc': []})

bad_rows = 0
good_rows = 0

with open(csv_path) as f:
    reader = csv.DictReader(f)
    for row in reader:
        try:
            s    = int(row['set_size'])
            mpki = float(row['mpki'])
            acc  = float(row['accuracy'])
            ipc  = float(row['ipc'])
            if mpki > 0 and acc > 0 and ipc > 0:
                data[s]['mpki'].append(mpki)
                data[s]['accuracy'].append(acc)
                data[s]['ipc'].append(ipc)
                good_rows += 1
        except Exception:
            bad_rows += 1

print(f"Good rows: {good_rows}, Bad rows: {bad_rows}")

# ── Geometric Mean ─────────────────────────────────────────
set_sizes        = sorted(data.keys())
geomean_mpki     = []
geomean_accuracy = []

print(f"\n{'Sets':>6} | {'Traces':>6} | {'GeoMean MPKI':>12} | {'GeoMean Acc%':>12}")
print("─" * 52)

for s in set_sizes:
    mv = data[s]['mpki']
    av = data[s]['accuracy']
    n  = len(mv)
    if n == 0:
        print(f"{s:>6} | NO DATA")
        continue
    gm_mpki = math.exp(sum(math.log(v) for v in mv) / n)
    gm_acc  = math.exp(sum(math.log(v) for v in av) / n)
    geomean_mpki.append(gm_mpki)
    geomean_accuracy.append(gm_acc)
    print(f"{s:>6} | {n:>6} | {gm_mpki:>12.4f} | {gm_acc:>11.4f}%")

# ── Plot ───────────────────────────────────────────────────
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle(
    'Conv-BTB: Effect of Number of Sets on Server Workloads\n'
    f'(Geometric Mean over {len(data[set_sizes[0]]["mpki"])} server traces)',
    fontsize=13, fontweight='bold'
)

# MPKI plot
ax1.plot(set_sizes, geomean_mpki, 'r-o',
         lw=2.5, ms=9, mfc='white', mew=2.5, mec='red')
for x, y in zip(set_sizes, geomean_mpki):
    ax1.annotate(f'{y:.3f}', (x, y),
                 textcoords='offset points', xytext=(0, 12),
                 ha='center', fontsize=9, fontweight='bold')
ax1.set_xscale('log', base=2)
ax1.set_xticks(set_sizes)
ax1.set_xticklabels([str(s) for s in set_sizes])
ax1.set_xlabel('Number of Sets (Log₂ Scale)', fontsize=12)
ax1.set_ylabel('Geometric Mean MPKI (Lower is Better)', fontsize=12)
ax1.set_title('Set Count vs GeoMean MPKI\n(All 35 Server Workloads)', fontsize=11)
ax1.grid(True, ls='--', alpha=0.6)
ax1.set_ylim(bottom=0)

# Accuracy plot
ax2.plot(set_sizes, geomean_accuracy, 'b-s',
         lw=2.5, ms=9, mfc='white', mew=2.5, mec='blue')
for x, y in zip(set_sizes, geomean_accuracy):
    ax2.annotate(f'{y:.3f}%', (x, y),
                 textcoords='offset points', xytext=(0, 12),
                 ha='center', fontsize=9, fontweight='bold')
ax2.set_xscale('log', base=2)
ax2.set_xticks(set_sizes)
ax2.set_xticklabels([str(s) for s in set_sizes])
ax2.set_xlabel('Number of Sets (Log₂ Scale)', fontsize=12)
ax2.set_ylabel('Geometric Mean Accuracy % (Higher is Better)', fontsize=12)
ax2.set_title('Set Count vs GeoMean Branch Prediction Accuracy\n(All 35 Server Workloads)', fontsize=11)
ax2.grid(True, ls='--', alpha=0.6)

plt.tight_layout()
out = os.path.expanduser('~/convbtb_geomean_results.png')
plt.savefig(out, dpi=150, bbox_inches='tight')
print(f"\n✓ Plot saved: {out}")
print(f"  Open in Windows: \\\\wsl$\\Ubuntu\\home\\tusha\\convbtb_geomean_results.png")
