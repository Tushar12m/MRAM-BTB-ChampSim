import csv, math, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from collections import defaultdict

# ── CSV reading and geomean ───────────────────────────────────
def read_csv(path, soft_col=None, hard_col=None):
    data = defaultdict(lambda: {
        'mpki':[], 'accuracy':[], 'ipc':[],
        'soft_lat':[], 'hard_lat':[]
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
                if soft_col and soft_col in row:
                    sl = float(row[soft_col] or 0)
                    if sl > 0: data[s]['soft_lat'].append(sl)
                if hard_col and hard_col in row:
                    hl = float(row[hard_col] or 0)
                    if hl > 0: data[s]['hard_lat'].append(hl)
            except (ValueError, KeyError):
                continue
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

def get_lat_map(data, key):
    lm = {}
    for s in sorted(data.keys()):
        vals = data[s].get(key, [])
        if vals: lm[s] = round(sum(vals)/len(vals))
    return lm

def nice_ylim(ax, *ydata, pad=0.22):
    all_v = [v for yd in ydata for v in yd if v > 0]
    if all_v: ax.set_ylim(0, max(all_v)*(1+pad))

def style_ax(ax, x_ticks):
    ax.set_xscale('log', base=2)
    ax.set_xticks(x_ticks)
    ax.set_xticklabels([str(s) for s in x_ticks], fontsize=10)
    ax.set_xlabel('Number of Sets (Log₂ Scale)', fontsize=12)
    ax.grid(True, ls='--', alpha=0.6)
    ax.legend(fontsize=9, loc='best')

def ann(ax, xs, ys, color, extra_label=None, oy=12, ox=0):
    for x, y in zip(xs, ys):
        lbl = f'{y:.3f}'
        if extra_label and x in extra_label:
            lbl += f'\n{extra_label[x]}'
        ax.annotate(lbl, (x,y), textcoords='offset points',
                    xytext=(ox,oy), ha='center', fontsize=7,
                    fontweight='bold', color=color)

# ── Load all three datasets ───────────────────────────────────
print("Loading CSVs...")

mlc_path  = os.path.expanduser('~/mlc_varlat_summary.csv')
slc_path  = os.path.expanduser('~/mram_varlat_summary.csv')
sram_path = os.path.expanduser('~/sram_varlat_summary.csv')

mlc_data  = read_csv(mlc_path,  soft_col='soft_latency', hard_col='hard_latency')
slc_data  = read_csv(slc_path,  soft_col='write_latency')
sram_data = read_csv(sram_path, soft_col='write_latency')

mlc_s,  mlc_m,  mlc_a,  mlc_i  = geomean(mlc_data)
slc_s,  slc_m,  slc_a,  slc_i  = geomean(slc_data)
sram_s, sram_m, sram_a, sram_i = geomean(sram_data)

mlc_soft_lat  = get_lat_map(mlc_data, 'soft_lat')
mlc_hard_lat  = get_lat_map(mlc_data, 'hard_lat')
slc_lat       = get_lat_map(slc_data, 'soft_lat')
sram_lat      = get_lat_map(sram_data,'soft_lat')

# Build annotation labels
mlc_lbl_map  = {s: f'S+{mlc_soft_lat.get(s,"?")} H+{mlc_hard_lat.get(s,"?")}' for s in mlc_s}
slc_lbl_map  = {s: f'+{slc_lat.get(s,"?")}' for s in slc_s}
sram_lbl_map = {s: f'+{sram_lat.get(s,"?")}' for s in sram_s}

print(f"MLC  sets: {mlc_s}")
print(f"SLC  sets: {slc_s}")
print(f"SRAM sets: {sram_s}")

# Print comparison table
print(f"\n{'Sets':>6}|{'SRAM IPC':>10}|{'SLC IPC':>9}|{'MLC IPC':>9}|"
      f"{'SRAM MPKI':>10}|{'SLC MPKI':>9}|{'MLC MPKI':>9}")
print("─"*66)
for s in mlc_s:
    if s in slc_s and s in sram_s:
        si = sram_s.index(s); li = slc_s.index(s); mi = mlc_s.index(s)
        print(f"{s:>6}|{sram_i[si]:>10.4f}|{slc_i[li]:>9.4f}|{mlc_i[mi]:>9.4f}|"
              f"{sram_m[si]:>10.4f}|{slc_m[li]:>9.4f}|{mlc_m[mi]:>9.4f}")

outdir = os.path.expanduser('~/')

mlc_lbl  = 'MRAM MLC CSM (16 ways, variable soft+hard latency)'
slc_lbl  = 'MRAM SLC (8 ways, variable latency +3/+4/+5/+6)'
sram_lbl = 'SRAM (8 ways, variable latency +1/+2/+3/+4)'

# ================================================================
# PLOTS 1-3: MLC only (512-4096)
# Shows MLC standalone performance
# Each point annotated with soft and hard latency for that set size
# ================================================================
for y, ylabel, style, fname in [
    (mlc_m, 'GeoMean MPKI (Lower is Better)',
     'r-o', 'mlc_plot1_mlc_only_mpki.png'),
    (mlc_a, 'GeoMean Accuracy % (Higher is Better)',
     'r-s', 'mlc_plot2_mlc_only_acc.png'),
    (mlc_i, 'GeoMean IPC (Higher is Better)',
     'r-^', 'mlc_plot3_mlc_only_ipc.png'),
]:
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.plot(mlc_s, y, style, lw=2.5, ms=9, mfc='white', mew=2.5, label=mlc_lbl)
    ann(ax, mlc_s, y, 'darkred', extra_label=mlc_lbl_map, oy=16)
    style_ax(ax, mlc_s)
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

# ================================================================
# PLOTS 4-6: MLC vs SLC comparison
# Both MRAM technologies — shows density vs latency trade-off
# MLC has 16 ways (more capacity → lower MPKI)
# MLC has higher write penalty → lower IPC
# ================================================================
for slc_y, mlc_y, ylabel, fname in [
    (slc_m, mlc_m, 'GeoMean MPKI (Lower is Better)',
     'mlc_plot4_mlc_vs_slc_mpki.png'),
    (slc_a, mlc_a, 'GeoMean Accuracy % (Higher is Better)',
     'mlc_plot5_mlc_vs_slc_acc.png'),
    (slc_i, mlc_i, 'GeoMean IPC (Higher is Better)',
     'mlc_plot6_mlc_vs_slc_ipc.png'),
]:
    all_ticks = sorted(set(list(slc_s)+list(mlc_s)))
    fig, ax = plt.subplots(figsize=(12, 7))
    ax.plot(slc_s, slc_y, 'b-s', lw=2.5, ms=9, mfc='white', mew=2.5, label=slc_lbl)
    ax.plot(mlc_s, mlc_y, 'r-o', lw=2.5, ms=9, mfc='white', mew=2.5, label=mlc_lbl)
    ann(ax, slc_s, slc_y, 'blue', extra_label=slc_lbl_map, oy=14, ox=-10)
    ann(ax, mlc_s, mlc_y, 'darkred', extra_label=mlc_lbl_map, oy=-24, ox=10)
    style_ax(ax, all_ticks)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_title(
        f'MRAM SLC (8 ways) vs MRAM MLC CSM (16 ways): {ylabel}\n'
        f'Both variable latency | 35 server workloads | GeoMean',
        fontsize=11)
    nice_ylim(ax, slc_y, mlc_y)
    plt.tight_layout()
    plt.savefig(outdir+fname, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✓ {fname}")

# ================================================================
# PLOTS 7-9: MLC vs SLC vs SRAM (three-way comparison)
# The complete picture: baseline SRAM, MRAM SLC, MRAM MLC
# Shows the full technology comparison
# ================================================================
for sy, ly, my, ylabel, fname in [
    (sram_m, slc_m, mlc_m, 'GeoMean MPKI (Lower is Better)',
     'mlc_plot7_threeway_mpki.png'),
    (sram_a, slc_a, mlc_a, 'GeoMean Accuracy % (Higher is Better)',
     'mlc_plot8_threeway_acc.png'),
    (sram_i, slc_i, mlc_i, 'GeoMean IPC (Higher is Better)',
     'mlc_plot9_threeway_ipc.png'),
]:
    all_ticks = sorted(set(list(sram_s)+list(slc_s)+list(mlc_s)))
    fig, ax = plt.subplots(figsize=(13, 8))

    ax.plot(sram_s, sy, 'g-D', lw=2.5, ms=9, mfc='white', mew=2.5, label=sram_lbl)
    ax.plot(slc_s,  ly, 'b-s', lw=2.5, ms=9, mfc='white', mew=2.5, label=slc_lbl)
    ax.plot(mlc_s,  my, 'r-o', lw=2.5, ms=9, mfc='white', mew=2.5, label=mlc_lbl)

    # Three sets of annotations at different offsets to avoid overlap
    ann(ax, sram_s, sy, 'green',   extra_label=sram_lbl_map, oy=14,  ox=0)
    ann(ax, slc_s,  ly, 'blue',    extra_label=slc_lbl_map,  oy=-18, ox=-10)
    ann(ax, mlc_s,  my, 'darkred', extra_label=mlc_lbl_map,  oy=-32, ox=10)

    style_ax(ax, all_ticks)
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_title(
        f'SRAM vs MRAM SLC vs MRAM MLC CSM: {ylabel}\n'
        f'SRAM: +1/+2/+3/+4 | SLC 8 ways: +3/+4/+5/+6 | '
        f'MLC 16 ways: S+3~6/H+7~13\n'
        f'35 server workloads | Geometric Mean',
        fontsize=10)
    nice_ylim(ax, sy, ly, my)
    plt.tight_layout()
    plt.savefig(outdir+fname, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✓ {fname}")

print("\n" + "="*60)
print("ALL 9 PLOTS SAVED")
print("="*60)
print("\nPlots 1-3:  MLC standalone (512-4096)")
print("            Each point shows soft+hard latency")
print("Plots 4-6:  MLC vs SLC comparison")
print("            Same MRAM technology, different organisation")
print("Plots 7-9:  Three-way: SRAM vs SLC vs MLC")
print("            Complete technology comparison")
print(f"\nExpected results:")
print(f"  MPKI:     MLC < SLC < SRAM (more ways → fewer evictions)")
print(f"  Accuracy: MLC > SLC > SRAM (more ways → better prediction)")
print(f"  IPC:      SRAM > SLC > MLC (more penalty → lower IPC)")
print(f"\nWindows: \\\\wsl$\\Ubuntu\\home\\tusha\\")
