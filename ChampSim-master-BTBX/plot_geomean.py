cat > ~/plot_geomean.py << 'EOF'
import csv
import math
import matplotlib.pyplot as plt
from collections import defaultdict
import os

# ── Read CSV ──────────────────────────────────────────────
csv_path = os.path.expanduser('~/convbtb_summary.csv')
results = defaultdict(lambda: {'mpki': [], 'accuracy': []})

with open(csv_path, 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        try:
            sets    = int(row['set_size'])
            mpki    = float(row['mpki'])
            accuracy = float(row['accuracy'])
            if mpki > 0 and accuracy > 0:
                results[sets]['mpki'].append(mpki)
                results[sets]['accuracy'].append(accuracy)
        except (ValueError, KeyError):
            continue  # skip bad rows

# ── Calculate Geometric Mean ──────────────────────────────
set_sizes       = sorted(results.keys())
geomean_mpki    = []
geomean_accuracy = []

print(f"{'Sets':>6} | {'Traces':>6} | {'GeoMean MPKI':>12} | {'GeoMean Acc%':>12}")
print("-" * 50)

for s in set_sizes:
    mpki_vals = results[s]['mpki']
    acc_vals  = results[s]['accuracy']
    
    # Geometric mean = (product of all values)^(1/n)
    gm_mpki = math.exp(sum(math.log(v) for v in mpki_vals) / len(mpki_vals))
    gm_acc  = math.exp(sum(math.log(v) for v in acc_vals)  / len(acc_vals))
    
    geomean_mpki.append(gm_mpki)
    geomean_accuracy.append(gm_acc)
    
    print(f"{s:>6} | {len(mpki_vals):>6} | {gm_mpki:>12.4f} | {gm_acc:>11.4f}%")

# ── Plot ──────────────────────────────────────────────────
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle('Conv-BTB: Effect of Set Size on Server Workloads\n'
             f'(Geometric Mean over {len(results[set_sizes[0]]["mpki"])} server traces)',
             fontsize=13, fontweight='bold')

# MPKI plot
ax1.plot(set_sizes, geomean_mpki, 'r-o',
         linewidth=2.5, markersize=9, markerfacecolor='white',
         markeredgewidth=2.5, markeredgecolor='red')
for x, y in zip(set_sizes, geomean_mpki):
    ax1.annotate(f'{y:.2f}', (x, y),
                 textcoords="offset points", xytext=(0, 10),
                 ha='center', fontsize=9)
ax1.set_xscale('log', base=2)
ax1.set_xticks(set_sizes)
ax1.set_xticklabels([str(s) for s in set_sizes])
ax1.set_xlabel('Number of Sets (Log₂ Scale)', fontsize=12)
ax1.set_ylabel('GeoMean MPKI (Lower is Better)', fontsize=12)
ax1.set_title('Set Size vs GeoMean MPKI', fontsize=12)
ax1.grid(True, linestyle='--', alpha=0.6)

# Accuracy plot
ax2.plot(set_sizes, geomean_accuracy, 'b-s',
         linewidth=2.5, markersize=9, markerfacecolor='white',
         markeredgewidth=2.5, markeredgecolor='blue')
for x, y in zip(set_sizes, geomean_accuracy):
    ax2.annotate(f'{y:.2f}%', (x, y),
                 textcoords="offset points", xytext=(0, 10),
                 ha='center', fontsize=9)
ax2.set_xscale('log', base=2)
ax2.set_xticks(set_sizes)
ax2.set_xticklabels([str(s) for s in set_sizes])
ax2.set_xlabel('Number of Sets (Log₂ Scale)', fontsize=12)
ax2.set_ylabel('GeoMean Accuracy % (Higher is Better)', fontsize=12)
ax2.set_title('Set Size vs GeoMean Accuracy', fontsize=12)
ax2.grid(True, linestyle='--', alpha=0.6)

plt.tight_layout()
out_path = os.path.expanduser('~/convbtb_geomean_results.png')
plt.savefig(out_path, dpi=150, bbox_inches='tight')
print(f"\nPlot saved: {out_path}")
plt.show()
EOF

echo "Plot script created!"
