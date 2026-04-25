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

# ── Load ──────────────────────────────────────────────────────
sram_data = read_csv(os.path.expanduser('~/convbtb_summary.csv'))
mram_data = read_csv(os.path.expanduser('~/mram_summary.csv'))

sram_sets, sram_mpki, sram_acc, sram_ipc = geomeans(sram_data)
mram_sets, mram_mpki, mram_acc, mram_ipc = geomeans(mram_data)

print(f"SRAM set sizes: {sram_sets}")
print(f"MRAM set sizes: {mram_sets}")

# ── Print table ───────────────────────────────────────────────
print(f"\n{'Sets':>6} | {'SRAM MPKI':>10} | {'MRAM MPKI':>10} | "
      f"{'SRAM IPC':>9} | {'MRAM IPC':>9}")
print("─" * 60)
for s in mram_sets:
    if s in sram_sets:
        si = sram_sets.index(s)
        mi = mram_sets.index(s)
        print(f"{s:>6} | {sram_mpki[si]:>10.4f} | {mram_mpki[mi]:>10.4f} | "
              f"{sram_ipc[si]:>9.4f} | {mram_ipc[mi]:>9.4f}")

# ── Plotting helper ───────────────────────────────────────────
def single_plot(sets, ydata, style, ylabel, title, fname,
                label=None, color=None):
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
    if label: ax.legend(fontsize=10)
    ax.set_ylim(bottom=0)
    plt.tight_layout()
    out = os.path.expanduser(f'~/{fname}')
    plt.savefig(out, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✓ {out}")

def compare_plot(s_sets, s_y, m_sets, m_y,
                 ylabel, title, fname,
                 s_label, m_label):
    all_sets = sorted(set(list(s_sets) + list(m_sets)))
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

# filter helper
def filt(all_s, all_y, keep):
    pairs = [(s,y) for s,y in zip(all_s,all_y) if s in keep]
    return [p[0] for p in pairs], [p[1] for p in pairs]

sram_label_7w = 'SRAM Conv-BTB (Task 1, 7 ways)'
mram_label    = 'MRAM Conv-BTB (+3 cycle latency, 8 ways)'

# ── PLOTS 1-3: MRAM only 64-4096 ─────────────────────────────
metrics = [
    (mram_mpki, 'GeoMean MPKI (Lower is Better)',
     'r-o', 'v1_plot1_mram_mpki_64to4096.png'),
    (mram_acc,  'GeoMean Accuracy % (Higher is Better)',
     'b-s', 'v1_plot2_mram_acc_64to4096.png'),
    (mram_ipc,  'GeoMean IPC (Higher is Better)',
     'g-^', 'v1_plot3_mram_ipc_64to4096.png'),
]
for ydata, ylabel, style, fname in metrics:
    single_plot(mram_sets, ydata, style, ylabel,
        f'MRAM Conv-BTB: {ylabel}\n'
        f'Sets 64–4096 | 35 server workloads | +3 cycle write latency | 8 ways',
        fname, label=mram_label)

# ── PLOTS 4-6: SRAM(64-4096,7ways) vs MRAM(64-4096,8ways) ────
comp_metrics = [
    (sram_mpki, mram_mpki, 'GeoMean MPKI (Lower is Better)',
     'v1_plot4_sram_vs_mram_mpki_64to4096.png'),
    (sram_acc,  mram_acc,  'GeoMean Accuracy % (Higher is Better)',
     'v1_plot5_sram_vs_mram_acc_64to4096.png'),
    (sram_ipc,  mram_ipc,  'GeoMean IPC (Higher is Better)',
     'v1_plot6_sram_vs_mram_ipc_64to4096.png'),
]
for sy, my, ylabel, fname in comp_metrics:
    compare_plot(
        sram_sets, sy, mram_sets, my, ylabel,
        f'SRAM (7 ways) vs MRAM (8 ways) Conv-BTB: {ylabel}\n'
        f'Sets 64–4096 | 35 server workloads | Geometric Mean',
        fname, sram_label_7w, mram_label)

# ── PLOTS 7-9: SRAM(64-4096) vs MRAM(512-4096) ───────────────
mram_512_sets = [s for s in mram_sets if s >= 512]
comp_512 = [
    (sram_mpki, 'GeoMean MPKI (Lower is Better)',
     'v1_plot7_sram64to4096_vs_mram512to4096_mpki.png'),
    (sram_acc,  'GeoMean Accuracy % (Higher is Better)',
     'v1_plot8_sram64to4096_vs_mram512to4096_acc.png'),
    (sram_ipc,  'GeoMean IPC (Higher is Better)',
     'v1_plot9_sram64to4096_vs_mram512to4096_ipc.png'),
]
for sy, ylabel, fname in comp_512:
    m_s, m_y_mpki   = filt(mram_sets, mram_mpki, mram_512_sets)
    m_s, m_y_acc    = filt(mram_sets, mram_acc,  mram_512_sets)
    m_s, m_y_ipc    = filt(mram_sets, mram_ipc,  mram_512_sets)
    # pick correct mram y
    if 'mpki' in fname: my = m_y_mpki
    elif 'acc'  in fname: my = m_y_acc
    else: my = m_y_ipc
    compare_plot(
        sram_sets, sy, m_s, my, ylabel,
        f'SRAM (7 ways, 64–4096) vs MRAM (8 ways, 512–4096): {ylabel}\n'
        f'35 server workloads | Geometric Mean',
        fname, sram_label_7w, mram_label)

print("\n✓ All 9 v1 plots saved (using 7-way SRAM vs 8-way MRAM)")
