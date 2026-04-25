import csv, math, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from collections import defaultdict

def read_csv(path, lat_col=None, soft_col=None, hard_col=None):
    data = defaultdict(lambda: {
        'mpki':[], 'accuracy':[], 'ipc':[],
        'lat':[], 'soft_lat':[], 'hard_lat':[]
    })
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
                if lat_col and lat_col in row:
                    v = float(row[lat_col] or 0)
                    if v > 0: data[s]['lat'].append(v)
                if soft_col and soft_col in row:
                    v = float(row[soft_col] or 0)
                    if v > 0: data[s]['soft_lat'].append(v)
                if hard_col and hard_col in row:
                    v = float(row[hard_col] or 0)
                    if v > 0: data[s]['hard_lat'].append(v)
            except: continue
    return data

def geomean(data):
    sets = sorted(data.keys())
    gm_m, gm_a, gm_i = [], [], []
    for s in sets:
        for lst, gm in [(data[s]['mpki'], gm_m),
                        (data[s]['accuracy'], gm_a),
                        (data[s]['ipc'], gm_i)]:
            n = len(lst)
            gm.append(math.exp(sum(math.log(v) for v in lst)/n) if n else 0)
    return sets, gm_m, gm_a, gm_i

def get_lat(data, key):
    return {s: round(sum(data[s][key])/len(data[s][key]))
            for s in data if data[s].get(key)}

def nice_ylim(ax, *ydata, pad=0.22):
    all_v = [v for yd in ydata for v in yd if v > 0]
    if all_v: ax.set_ylim(0, max(all_v)*(1+pad))

def style(ax, ticks):
    ax.set_xscale('log', base=2)
    ax.set_xticks(ticks)
    ax.set_xticklabels([str(s) for s in ticks], fontsize=10)
    ax.set_xlabel('Number of Sets (Log₂ Scale)', fontsize=12)
    ax.grid(True, ls='--', alpha=0.6)
    ax.legend(fontsize=9, loc='best')

def ann(ax, xs, ys, color, lmap=None, oy=12, ox=0):
    for x, y in zip(xs, ys):
        lbl = f'{y:.3f}'
        if lmap and x in lmap: lbl += f'\n{lmap[x]}'
        ax.annotate(lbl, (x,y), textcoords='offset points',
                    xytext=(ox,oy), ha='center', fontsize=7,
                    fontweight='bold', color=color)

# ── Load data ─────────────────────────────────────────────────
print("Loading CSVs...")
mlc_data  = read_csv(os.path.expanduser('~/mlc_varlat_v2_summary.csv'),
                     soft_col='soft_latency', hard_col='hard_latency')
slc_data  = read_csv(os.path.expanduser('~/mram_varlat_summary.csv'),
                     lat_col='write_latency')
sram_data = read_csv(os.path.expanduser('~/sram_varlat_summary.csv'),
                     lat_col='write_latency')

mlc_s, mlc_m, mlc_a, mlc_i   = geomean(mlc_data)
slc_s, slc_m, slc_a, slc_i   = geomean(slc_data)
sram_s, sram_m, sram_a, sram_i = geomean(sram_data)

mlc_soft = get_lat(mlc_data, 'soft_lat')
mlc_hard = get_lat(mlc_data, 'hard_lat')
slc_lat  = get_lat(slc_data,  'lat')
sram_lat = get_lat(sram_data, 'lat')

mlc_ann  = {s: f'S+{mlc_soft.get(s,"?")} H+{mlc_hard.get(s,"?")}' for s in mlc_s}
slc_ann  = {s: f'+{slc_lat.get(s,"?")}' for s in slc_s}
sram_ann = {s: f'+{sram_lat.get(s,"?")}' for s in sram_s}

print(f"MLC  sets: {mlc_s}")
print(f"SLC  sets: {slc_s}")
print(f"SRAM sets: {sram_s}")

# Comparison table
print(f"\n{'Sets':>6}|{'SRAM IPC':>10}|{'SLC IPC':>9}|{'MLC IPC':>9}|"
      f"{'SRAM MPKI':>10}|{'SLC MPKI':>9}|{'MLC MPKI':>9}")
print("─"*66)
for s in mlc_s:
    if s in slc_s and s in sram_s:
        si=sram_s.index(s); li=slc_s.index(s); mi=mlc_s.index(s)
        print(f"{s:>6}|{sram_i[si]:>10.4f}|{slc_i[li]:>9.4f}|{mlc_i[mi]:>9.4f}|"
              f"{sram_m[si]:>10.4f}|{slc_m[li]:>9.4f}|{mlc_m[mi]:>9.4f}")

outdir = os.path.expanduser('~/')
mlc_lbl  = 'MRAM MLC CSM (16 ways, variable soft+hard latency)'
slc_lbl  = 'MRAM SLC (8 ways, +3/+4/+5/+6 cycles)'
sram_lbl = 'SRAM (8 ways, +1/+2/+3/+4 cycles)'

# PLOTS 1-3: MLC only (512-4096)
for y, ylabel, style_str, fname in [
    (mlc_m, 'GeoMean MPKI (Lower is Better)',       'r-o', 'mlcv2_plot1_mlc_mpki.png'),
    (mlc_a, 'GeoMean Accuracy % (Higher is Better)','r-s', 'mlcv2_plot2_mlc_acc.png'),
    (mlc_i, 'GeoMean IPC (Higher is Better)',        'r-^', 'mlcv2_plot3_mlc_ipc.png'),
]:
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.plot(mlc_s, y, style_str, lw=2.5, ms=9, mfc='white', mew=2.5, label=mlc_lbl)
    ann(ax, mlc_s, y, 'darkred', lmap=mlc_ann, oy=16)
    style(ax, mlc_s)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_title(
        f'MRAM MLC CSM: {ylabel}\n'
        f'512→S+3/H+7 | 1024→S+4/H+9 | 2048→S+5/H+11 | 4096→S+6/H+13\n'
        f'16 ways (0-7 soft, 8-15 hard) | 35 server workloads',
        fontsize=10)
    nice_ylim(ax, y)
    plt.tight_layout()
    plt.savefig(outdir+fname, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✓ {fname}")

# PLOTS 4-6: MLC vs SLC
for sy, my, ylabel, fname in [
    (slc_m, mlc_m, 'GeoMean MPKI (Lower is Better)',
     'mlcv2_plot4_mlc_vs_slc_mpki.png'),
    (slc_a, mlc_a, 'GeoMean Accuracy % (Higher is Better)',
     'mlcv2_plot5_mlc_vs_slc_acc.png'),
    (slc_i, mlc_i, 'GeoMean IPC (Higher is Better)',
     'mlcv2_plot6_mlc_vs_slc_ipc.png'),
]:
    all_ticks = sorted(set(slc_s+mlc_s))
    fig, ax = plt.subplots(figsize=(12, 7))
    ax.plot(slc_s, sy, 'b-s', lw=2.5, ms=9, mfc='white', mew=2.5, label=slc_lbl)
    ax.plot(mlc_s, my, 'r-o', lw=2.5, ms=9, mfc='white', mew=2.5, label=mlc_lbl)
    ann(ax, slc_s, sy, 'blue', lmap=slc_ann, oy=14, ox=-10)
    ann(ax, mlc_s, my, 'darkred', lmap=mlc_ann, oy=-24, ox=10)
    style(ax, all_ticks)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_title(
        f'MRAM SLC (8 ways) vs MRAM MLC CSM (16 ways): {ylabel}\n'
        f'Both variable latency | 35 server workloads | GeoMean',
        fontsize=11)
    nice_ylim(ax, sy, my)
    plt.tight_layout()
    plt.savefig(outdir+fname, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✓ {fname}")

# PLOTS 7-9: SRAM vs SLC vs MLC (three-way)
for sy, ly, my, ylabel, fname in [
    (sram_m, slc_m, mlc_m, 'GeoMean MPKI (Lower is Better)',
     'mlcv2_plot7_threeway_mpki.png'),
    (sram_a, slc_a, mlc_a, 'GeoMean Accuracy % (Higher is Better)',
     'mlcv2_plot8_threeway_acc.png'),
    (sram_i, slc_i, mlc_i, 'GeoMean IPC (Higher is Better)',
     'mlcv2_plot9_threeway_ipc.png'),
]:
    all_ticks = sorted(set(sram_s+slc_s+mlc_s))
    fig, ax = plt.subplots(figsize=(13, 8))
    ax.plot(sram_s, sy, 'g-D', lw=2.5, ms=9, mfc='white', mew=2.5, label=sram_lbl)
    ax.plot(slc_s,  ly, 'b-s', lw=2.5, ms=9, mfc='white', mew=2.5, label=slc_lbl)
    ax.plot(mlc_s,  my, 'r-o', lw=2.5, ms=9, mfc='white', mew=2.5, label=mlc_lbl)
    ann(ax, sram_s, sy, 'green',   lmap=sram_ann, oy=14,  ox=0)
    ann(ax, slc_s,  ly, 'blue',    lmap=slc_ann,  oy=-18, ox=-10)
    ann(ax, mlc_s,  my, 'darkred', lmap=mlc_ann,  oy=-32, ox=10)
    style(ax, all_ticks)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_title(
        f'SRAM vs MRAM SLC vs MRAM MLC CSM: {ylabel}\n'
        f'SRAM +1/+2/+3/+4 | SLC +3/+4/+5/+6 | MLC S+3~6/H+7~13\n'
        f'35 server workloads | GeoMean',
        fontsize=10)
    nice_ylim(ax, sy, ly, my)
    plt.tight_layout()
    plt.savefig(outdir+fname, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✓ {fname}")

print("\n✓ All 9 plots saved to ~/mlcv2_plot*.png")
print(f"\nWindows: \\\\wsl$\\Ubuntu\\home\\tusha\\")
