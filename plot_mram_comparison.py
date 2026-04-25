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

# ── Load data ─────────────────────────────────────────────────
sram_csv = os.path.expanduser('~/convbtb_summary.csv')
mram_csv = os.path.expanduser('~/mram_summary.csv')

print("Loading SRAM (Task 1)...")
sram_data = read_csv(sram_csv)
sram_sets, sram_mpki, sram_acc, sram_ipc = compute_geomeans(sram_data)
print(f"  Set sizes: {sram_sets}")

print("Loading MRAM (Task 4)...")
mram_data = read_csv(mram_csv)
mram_sets, mram_mpki, mram_acc, mram_ipc = compute_geomeans(mram_data)
print(f"  Set sizes: {mram_sets}")

# ── Print comparison table ────────────────────────────────────
print(f"\n{'Sets':>6} | {'SRAM MPKI':>10} | {'MRAM MPKI':>10} | "
      f"{'SRAM IPC':>9} | {'MRAM IPC':>9} | {'SRAM Acc%':>10} | {'MRAM Acc%':>10}")
print("─" * 85)
for s in mram_sets:
    if s in sram_sets:
        si = sram_sets.index(s)
        mi = mram_sets.index(s)
        print(f"{s:>6} | {sram_mpki[si]:>10.4f} | {mram_mpki[mi]:>10.4f} | "
              f"{sram_ipc[si]:>9.4f} | {mram_ipc[mi]:>9.4f} | "
              f"{sram_acc[si]:>9.3f}% | {mram_acc[mi]:>9.3f}%")

# ── PLOTS 1,2,3: MRAM only (512-4096) ────────────────────────
mram_metrics = [
    (mram_mpki, 'GeoMean MPKI (Lower is Better)',
     'r-o', 'plot1_mram_mpki.png'),
    (mram_acc,  'GeoMean Accuracy % (Higher is Better)',
     'b-s', 'plot2_mram_accuracy.png'),
    (mram_ipc,  'GeoMean IPC (Higher is Better)',
     'g-^', 'plot3_mram_ipc.png'),
]

for ydata, ylabel, style, fname in mram_metrics:
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(mram_sets, ydata, style,
            lw=2.5, ms=9, mfc='white', mew=2.5,
            label='MRAM Conv-BTB (+3 cycle write latency, 8 ways)')
    for x, y in zip(mram_sets, ydata):
        ax.annotate(f'{y:.3f}', (x, y),
                    textcoords='offset points', xytext=(0, 12),
                    ha='center', fontsize=9, fontweight='bold')
    ax.set_xscale('log', base=2)
    ax.set_xticks(mram_sets)
    ax.set_xticklabels([str(s) for s in mram_sets])
    ax.set_xlabel('Number of Sets (Log₂ Scale)', fontsize=12)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_title(
        f'MRAM Conv-BTB: {ylabel}\n'
        f'Set sizes 512–4096 | 35 server workloads | '
        f'+3 cycle write latency | 8 ways',
        fontsize=11)
    ax.grid(True, ls='--', alpha=0.6)
    ax.legend(fontsize=10)
    ax.set_ylim(bottom=0)
    plt.tight_layout()
    out = os.path.expanduser(f'~/{fname}')
    plt.savefig(out, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✓ Saved: {out}")

# ── Helper: filter SRAM data to only matching set sizes ───────
def filter_sram(target_sets):
    filtered_sets = [s for s in sram_sets if s in target_sets]
    filtered_mpki = [sram_mpki[sram_sets.index(s)] for s in filtered_sets]
    filtered_acc  = [sram_acc[sram_sets.index(s)]  for s in filtered_sets]
    filtered_ipc  = [sram_ipc[sram_sets.index(s)]  for s in filtered_sets]
    return filtered_sets, filtered_mpki, filtered_acc, filtered_ipc

# ── PLOTS 4,5,6: SRAM vs MRAM comparison (512-4096) ──────────
# SRAM filtered to only 512,1024,2048,4096 for fair comparison
s_sets, s_mpki, s_acc, s_ipc = filter_sram(mram_sets)

comparison_512 = [
    (s_mpki,  mram_mpki, 'GeoMean MPKI (Lower is Better)',
     'plot4_compare_mpki_512to4096.png'),
    (s_acc,   mram_acc,  'GeoMean Accuracy % (Higher is Better)',
     'plot5_compare_accuracy_512to4096.png'),
    (s_ipc,   mram_ipc,  'GeoMean IPC (Higher is Better)',
     'plot6_compare_ipc_512to4096.png'),
]

for sy, my, ylabel, fname in comparison_512:
    fig, ax = plt.subplots(figsize=(11, 7))
    ax.plot(s_sets, sy, 'b-s',
            lw=2.5, ms=9, mfc='white', mew=2.5,
            label='SRAM Conv-BTB (Task 1, 7 ways)')
    ax.plot(mram_sets, my, 'r-o',
            lw=2.5, ms=9, mfc='white', mew=2.5,
            label='MRAM Conv-BTB (+3 cycle latency, 8 ways)')
    for x, y in zip(s_sets, sy):
        ax.annotate(f'{y:.3f}', (x, y),
                    textcoords='offset points', xytext=(-10, 10),
                    ha='center', fontsize=9, color='blue', fontweight='bold')
    for x, y in zip(mram_sets, my):
        ax.annotate(f'{y:.3f}', (x, y),
                    textcoords='offset points', xytext=(10, -16),
                    ha='center', fontsize=9, color='red', fontweight='bold')
    ax.set_xscale('log', base=2)
    ax.set_xticks(s_sets)
    ax.set_xticklabels([str(s) for s in s_sets])
    ax.set_xlabel('Number of Sets (Log₂ Scale)', fontsize=12)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_title(
        f'SRAM vs MRAM Conv-BTB: {ylabel}\n'
        f'Set sizes 512–4096 | 35 server workloads | Geometric Mean',
        fontsize=11)
    ax.grid(True, ls='--', alpha=0.6)
    ax.legend(fontsize=11)
    ax.set_ylim(bottom=0)
    plt.tight_layout()
    out = os.path.expanduser(f'~/{fname}')
    plt.savefig(out, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✓ Saved: {out}")

# ── PLOTS 7,8,9: SRAM (all 7) vs MRAM (512-4096) on same axes
# This shows the full SRAM curve alongside MRAM range
comparison_full = [
    (sram_mpki, mram_mpki, 'GeoMean MPKI (Lower is Better)',
     'plot7_compare_mpki_full.png'),
    (sram_acc,  mram_acc,  'GeoMean Accuracy % (Higher is Better)',
     'plot8_compare_accuracy_full.png'),
    (sram_ipc,  mram_ipc,  'GeoMean IPC (Higher is Better)',
     'plot9_compare_ipc_full.png'),
]

for sy, my, ylabel, fname in comparison_full:
    fig, ax = plt.subplots(figsize=(13, 7))
    ax.plot(sram_sets, sy, 'b-s',
            lw=2.5, ms=9, mfc='white', mew=2.5,
            label='SRAM Conv-BTB (Task 1, sets 64–4096, 7 ways)')
    ax.plot(mram_sets, my, 'r-o',
            lw=2.5, ms=9, mfc='white', mew=2.5,
            label='MRAM Conv-BTB (+3 cycle latency, sets 512–4096, 8 ways)')
    for x, y in zip(sram_sets, sy):
        ax.annotate(f'{y:.3f}', (x, y),
                    textcoords='offset points', xytext=(-8, 10),
                    ha='center', fontsize=8, color='blue')
    for x, y in zip(mram_sets, my):
        ax.annotate(f'{y:.3f}', (x, y),
                    textcoords='offset points', xytext=(8, -16),
                    ha='center', fontsize=8, color='red')

    # Combine all set sizes for x-axis ticks
    all_sets = sorted(set(sram_sets + mram_sets))
    ax.set_xscale('log', base=2)
    ax.set_xticks(all_sets)
    ax.set_xticklabels([str(s) for s in all_sets])
    ax.set_xlabel('Number of Sets (Log₂ Scale)', fontsize=12)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_title(
        f'SRAM vs MRAM Conv-BTB: {ylabel}\n'
        f'SRAM: sets 64–4096 | MRAM: sets 512–4096 | '
        f'35 server workloads | Geometric Mean',
        fontsize=11)
    ax.grid(True, ls='--', alpha=0.6)
    ax.legend(fontsize=11)
    ax.set_ylim(bottom=0)
    plt.tight_layout()
    out = os.path.expanduser(f'~/{fname}')
    plt.savefig(out, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✓ Saved: {out}")

print("\n" + "="*55)
print("ALL 9 PLOTS SAVED!")
print("="*55)
print("\nPlots 1-3: MRAM only (512-4096)")
print("Plots 4-6: SRAM vs MRAM comparison (512-4096)")
print("Plots 7-9: SRAM full (64-4096) vs MRAM (512-4096)")
print(f"\nWindows path: \\\\wsl$\\Ubuntu\\home\\tusha\\")
