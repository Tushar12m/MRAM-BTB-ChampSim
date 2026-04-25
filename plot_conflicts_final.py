import os, re
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

set_sizes = [64, 128, 256, 512, 1024, 2048, 4096]
totals = []
avgs = []
maxes = []

results_dir = os.path.expanduser('~/conflict_results')

print("\n" + "="*55)
print(f"{'Sets':>6} | {'Total Evictions':>17} | {'Avg/Set':>10} | {'Max/Set':>10}")
print("="*55)

for s in set_sizes:
    filepath = os.path.join(results_dir, f'conflicts_{s}sets.txt')
    tot_val, avg_val, max_val = 0, 0.0, 0
    
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            content = f.read()
            
            # STRICTLY isolate Partition 0 data
            match = re.search(r'\[CONFLICT\] Partition=0.*?total=(\d+).*?avg_per_set=([\d\.]+).*?max=(\d+)', content)
            if match:
                tot_val = int(match.group(1))
                avg_val = float(match.group(2))
                max_val = int(match.group(3))
                
    totals.append(tot_val)
    avgs.append(avg_val)
    maxes.append(max_val)
    
    print(f"{s:>6} | {tot_val:>17,} | {avg_val:>10.2f} | {max_val:>10,}")

# --- Plotting to match your uploaded image exactly ---
fig, axes = plt.subplots(1, 3, figsize=(18, 6))
fig.suptitle('Conv-BTB: Conflict Evictions vs Number of Sets\n(trace: server_001, warmup=50M, simulation=50M instructions)', fontsize=15, fontweight='bold')

plots = [
    (axes[0], totals, 'red', 'o', 'Total Evictions', 'Total Conflicts vs Set Count\n(lower = better)'),
    (axes[1], avgs, 'blue', 's', 'Average Conflicts Per Set', 'Avg Conflicts/Set vs Set Count\n(lower = better)'),
    (axes[2], maxes, 'green', '^', 'Max Conflicts in Any Single Set', 'Hottest Set Conflicts vs Set Count\n(lower = better)')
]

for ax, y_data, color, marker, ylabel, title in plots:
    # Styling the lines and markers exactly like the reference image
    ax.plot(set_sizes, y_data, color=color, marker=marker, linewidth=2.5, 
            markersize=10, markerfacecolor='white', markeredgewidth=2.5)
    
    # Adding floating text labels
    for x, y in zip(set_sizes, y_data):
        ax.annotate(f'{int(y):,}', (x, y), textcoords='offset points', xytext=(0, 10), 
                    ha='center', fontsize=9, fontweight='bold')
        
    # Axis formatting
    ax.set_xscale('log', base=2)
    ax.set_xticks(set_sizes)
    ax.set_xticklabels([str(x) for x in set_sizes])
    ax.set_xlabel('Number of Sets (Log₂ Scale)', fontsize=12)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_title(title, fontsize=12)
    ax.grid(True, linestyle='--', alpha=0.6)
    ax.set_ylim(bottom=0)

plt.tight_layout()
out_path = os.path.expanduser('~/conflict_analysis_final.png')
plt.savefig(out_path, dpi=150, bbox_inches='tight')
print("="*55)
print(f"SUCCESS! Clean graph saved to: {out_path}")
