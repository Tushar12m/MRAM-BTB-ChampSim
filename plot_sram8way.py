import csv
import math
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from collections import defaultdict

def read_csv(path):
    data = defaultdict(lambda: {'mpki': [], 'accuracy': [], 'ipc': []})
    with open(path) as f:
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
            except:
                continue
    return data

def compute_geomeans(data):
    set_sizes   = sorted(data.keys())
    gm_mpki     = []
    gm_accuracy = []
    gm_ipc      = []
    for s in set_sizes:
        mv = data[s]['mpki']
        av = data[s]['accuracy']
        iv = data[s]['ipc']
        n  = len(mv)
        if n == 0:
            gm_mpki.append(0); gm_accuracy.append(0); gm_ipc.append(0)
        else:
            gm_mpki.append(math.exp(sum(math.log(v) for v in mv) / n))
            gm_accuracy.append(math.exp(sum(math.log(v) for v in av) / n))
            gm_ipc.append(math.exp(sum(math.log(v) for v in iv) / n))
    return set_sizes, gm_mpki, gm_accuracy, gm_ipc

# Load data - Ensure your CSV is named exactly this!
csv_path = os.path.expanduser('~/sram8way_summary.csv')
print("Loading 8-Way SRAM data from:", csv_path)

if not os.path.exists(csv_path):
    print(f"ERROR: Could not find {csv_path}!")
    exit(1)

data = read_csv(csv_path)
sets, mpki, acc, ipc = compute_geomeans(data)

# Setup Metrics for plotting
metrics = [
    (ipc,  'GeoMean IPC (Higher is Better)',        'g-^', 'task1_8way_ipc.png'),
    (acc,  'GeoMean Accuracy % (Higher is Better)', 'r-o', 'task1_8way_accuracy.png'),
    (mpki, 'GeoMean MPKI (Lower is Better)',        'b-s', 'task1_8way_mpki.png'),
]

print("\nGenerating 8-Way Task 1 Plots with custom fixed margins...")
for ydata, ylabel, style, fname in metrics:
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Plot the line
    ax.plot(sets, ydata, style, lw=2.5, ms=9, mfc='white', mew=2.5, 
            label='SRAM Conv-BTB (Task 1, 8 ways)')
            
    # Add number annotations above each point
    for x, y in zip(sets, ydata):
        ax.annotate(f'{y:.3f}', (x, y), textcoords='offset points', xytext=(0, 12), 
                    ha='center', fontsize=9, fontweight='bold')
                    
    ax.set_xscale('log', base=2)
    ax.set_xticks(sets)
    ax.set_xticklabels([str(s) for s in sets])
    ax.set_xlabel('Number of Sets (Log₂ Scale)', fontsize=12)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_title(f'Task 1 (SRAM 8-Way): {ylabel}\n35 server workloads', fontsize=11)
    ax.grid(True, ls='--', alpha=0.6)
    ax.legend(fontsize=10)
    
    # ── KEY CHANGE: CUSTOM HARDCODED MARGINS ──
    if 'IPC' in ylabel:
        ax.set_ylim(0, 1.0)        # Fixed at 1.0 for IPC
    elif 'Accuracy' in ylabel:
        ax.set_ylim(0, 120)        # Fixed at 120 for Accuracy
    else:
        # For MPKI (which can vary wildly), we still auto-calculate but give it a larger 25% buffer
        ax.set_ylim(0, max(ydata) * 1.25)
    # ── KEY CHANGE END ──
    
    plt.tight_layout()
    out = os.path.expanduser(f'~/{fname}')
    plt.savefig(out, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✓ Saved: {out}")

print("\nDone! All 8-way plots with clean margins saved in your home directory.")
