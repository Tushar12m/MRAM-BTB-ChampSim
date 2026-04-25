import csv, math, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from collections import defaultdict

def read_csv(path):
    data = defaultdict(lambda: {'mpki':[], 'accuracy':[], 'ipc':[]})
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
            except: continue
    return data

def geomeans(data):
    sets = sorted(data.keys())
    gm   = {'mpki':[], 'acc':[], 'ipc':[]}
    for s in sets:
        for key, vals in [('mpki', data[s]['mpki']),
                          ('acc',  data[s]['accuracy']),
                          ('ipc',  data[s]['ipc'])]:
            n = len(vals)
            gm[key].append(
                math.exp(sum(math.log(v) for v in vals)/n) if n else 0)
    return sets, gm['mpki'], gm['acc'], gm['ipc']

def filt(all_s, all_y, keep_sizes):
    pairs = [(s,y) for s,y in zip(all_s, all_y) if s in keep_sizes]
    return [p[0] for p in pairs], [p[1] for p in pairs]

def single_plot(sets, ydata, style, ylabel, title, fname, label):
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(sets, ydata, style, lw=2.5, ms=9,
            mfc='white', mew=2.5, label=label)
    for x, y in zip(sets, ydata):
        ax.annotate(f'{y:.3f}', (x,y),
                    textcoords='offset points', xytext=(0,12),
                    ha='center', fontsize=9, fontweight='bold')
    ax.set_xscale('log', base=2)
    ax.set_xticks(sets)
    ax.set_xticklabels([str(s) for s in sets])
    ax.set_xlabel('Number of Sets (Log₂ Scale)', fontsize=12)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_title(title, fontsize=11)
    ax.grid(True, ls='--', alpha=0.6)
    ax.legend(fontsize=10)
    ax.set_ylim(bottom=0)
    plt.tight_layout()
    out = os.path.expanduser(f'~/{fname}')
    plt.savefig(out, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✓ {out}")

def compare_plot(s_sets, s_y, m_sets, m_y,
                 ylabel, title, fname, s_label, m_label):
    all_sets = sorted(set(list(s_sets)+list(m_sets)))
    fig, ax  = plt.subplots(figsize=(13, 7))
    ax.plot(s_sets, s_y, 'b-s', lw=2.5, ms=9,
            mfc='white', mew=2.5, label=s_label)
    ax.plot(m_sets, m_y, 'r-o', lw=2.5, ms=9,
            mfc='white', mew=2.5, label=m_label)
    for x, y in zip(s_sets, s_y):
        ax.annotate(f'{y:.3f}', (x,y),
                    textcoords='offset points', xytext=(-10,10),
                    ha='center', fontsize=8, color='blue', fontweight='bold')
    for x, y in zip(m_sets, m_y):
        ax.annotate(f'{y:.3f}', (x,y),
                    textcoords='offset points', xytext=(10,-16),
                    ha='center', fontsize=8, color='red', fontweight='bold')
    ax.set_xscale('log', base=2)
    ax.set_xticks(all_sets)
    ax.set_xticklabels([str(s) for s in all_sets])
    ax.set_xlabel('Number of Sets (Log₂ Scale)', fontsize=12)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_title(title, fontsize=11)
    ax.grid(True, ls='--', alpha=0.6)
    ax.legend(fontsize=11)
    ax.set_ylim(bottom=0)
    plt.tight_layout()
    out = os.path.expanduser(f'~/{fname}')
    plt.savefig(out, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✓ {out}")

# ── Load data ─────────────────────────────────────────────────
print("Loading SRAM 8-way data...")
sram8_data = read_csv(os.path.expanduser('~/sram8way_summary.csv'))
sram8_sets, sram8_mpki, sram8_acc, sram8_ipc = geomeans(sram8_data)
print(f"  Set sizes: {sram8_sets}")

print("Loading MRAM 8-way data...")
mram_data = read_csv(os.path.expanduser('~/mram_summary.csv'))
mram_sets, mram_mpki, mram_acc, mram_ipc = geomeans(mram_data)
print(f"  Set sizes: {mram_sets}")

# Labels
sram_lbl = 'SRAM Conv-BTB (8 ways, no write penalty)'
mram_lbl = 'MRAM Conv-BTB (8 ways, +3 cycle write latency)'

# ── Print comparison table ────────────────────────────────────
print(f"\n{'Sets':>6} | {'SRAM MPKI':>10} | {'MRAM MPKI':>10} | "
      f"{'SRAM IPC':>9} | {'MRAM IPC':>9}")
print("─"*60)
for s in mram_sets:
    if s in sram8_sets:
        si = sram8_sets.index(s)
        mi = mram_sets.index(s)
        print(f"{s:>6} | {sram8_mpki[si]:>10.4f} | {mram_mpki[mi]:>10.4f} | "
              f"{sram8_ipc[si]:>9.4f} | {mram_ipc[mi]:>9.4f}")

# ================================================================
# GROUP A — SRAM 8-way (64-4096) vs MRAM 8-way (512-4096)
# 3 MRAM-only + 3 comparison + 3 full SRAM with MRAM overlay
# ================================================================
mram_512plus = [s for s in mram_sets if s >= 512]

# Plots 1-3: MRAM only (512-4096)
for ydata, ylabel, style, fname in [
    (mram_mpki, 'GeoMean MPKI (Lower is Better)',
     'r-o', 'final_A1_mram_mpki.png'),
    (mram_acc,  'GeoMean Accuracy % (Higher is Better)',
     'b-s', 'final_A2_mram_acc.png'),
    (mram_ipc,  'GeoMean IPC (Higher is Better)',
     'g-^', 'final_A3_mram_ipc.png'),
]:
    single_plot(mram_sets, ydata, style, ylabel,
        f'MRAM Conv-BTB: {ylabel}\n'
        f'Sets 64–4096 | 35 server workloads | +3 cycle write latency | 8 ways',
        fname, mram_lbl)

# Plots 4-6: SRAM 8way (64-4096) vs MRAM 8way (64-4096)
for sy, my, ylabel, fname in [
    (sram8_mpki, mram_mpki, 'GeoMean MPKI (Lower is Better)',
     'final_A4_sram8_vs_mram_mpki_64to4096.png'),
    (sram8_acc,  mram_acc,  'GeoMean Accuracy % (Higher is Better)',
     'final_A5_sram8_vs_mram_acc_64to4096.png'),
    (sram8_ipc,  mram_ipc,  'GeoMean IPC (Higher is Better)',
     'final_A6_sram8_vs_mram_ipc_64to4096.png'),
]:
    compare_plot(
        sram8_sets, sy, mram_sets, my, ylabel,
        f'SRAM vs MRAM Conv-BTB (both 8 ways): {ylabel}\n'
        f'SRAM: sets 64–4096 | MRAM: sets 64–4096 | 35 workloads | GeoMean',
        fname, sram_lbl, mram_lbl)

# Plots 7-9: SRAM 8way (64-4096) vs MRAM 8way (512-4096)
for sy, ylabel, fname in [
    (sram8_mpki, 'GeoMean MPKI (Lower is Better)',
     'final_A7_sram8_64to4096_vs_mram_512to4096_mpki.png'),
    (sram8_acc,  'GeoMean Accuracy % (Higher is Better)',
     'final_A8_sram8_64to4096_vs_mram_512to4096_acc.png'),
    (sram8_ipc,  'GeoMean IPC (Higher is Better)',
     'final_A9_sram8_64to4096_vs_mram_512to4096_ipc.png'),
]:
    m_s512, m_mpki512 = filt(mram_sets, mram_mpki, mram_512plus)
    m_s512, m_acc512  = filt(mram_sets, mram_acc,  mram_512plus)
    m_s512, m_ipc512  = filt(mram_sets, mram_ipc,  mram_512plus)
    if 'mpki' in fname: my = m_mpki512
    elif 'acc' in fname: my = m_acc512
    else: my = m_ipc512
    compare_plot(
        sram8_sets, sy, m_s512, my, ylabel,
        f'SRAM (8 ways, 64–4096) vs MRAM (8 ways, 512–4096): {ylabel}\n'
        f'35 server workloads | Geometric Mean',
        fname, sram_lbl, mram_lbl)

print("\n" + "="*60)
print("ALL PLOTS SAVED!")
print("="*60)
print("\nGroup A — SRAM 8-way vs MRAM 8-way:")
print("  final_A1 to A3: MRAM only (64-4096)")
print("  final_A4 to A6: SRAM(64-4096) vs MRAM(64-4096)")
print("  final_A7 to A9: SRAM(64-4096) vs MRAM(512-4096)")
print(f"\nWindows: \\\\wsl$\\Ubuntu\\home\\tusha\\")
