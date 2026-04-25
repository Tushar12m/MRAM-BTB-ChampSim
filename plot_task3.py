import csv
import os
import math
import matplotlib
matplotlib.use('Agg')
# Agg = non-interactive backend
# Needed in WSL where there is no display
# Without this line, matplotlib tries to open a window and crashes

import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
# mcolors gives us access to colormaps for heatmap coloring

set_sizes = [512, 1024]

for s in set_sizes:
    csv_path = os.path.expanduser(f'~/conflict_per_set_{s}.csv')

    if not os.path.exists(csv_path):
        print(f"CSV not found: {csv_path}")
        continue

    # ── Read CSV ─────────────────────────────────────────────────────
    set_indices = []
    conflicts   = []

    with open(csv_path) as f:
        reader = csv.DictReader(f)
        # DictReader reads each row as a dictionary
        # {'set_index': '0', 'conflicts': '847'}
        for row in reader:
            set_indices.append(int(row['set_index']))
            conflicts.append(int(row['conflicts']))

    print(f"\nPlotting {s} sets:")
    print(f"  Data points: {len(conflicts)}")
    print(f"  Max conflicts: {max(conflicts):,} at set {conflicts.index(max(conflicts))}")
    print(f"  Total: {sum(conflicts):,}")

    # ── Create figure with 2 subplots ────────────────────────────────
    fig, (ax_bar, ax_heat) = plt.subplots(
        2, 1,
        figsize=(16, 10),
        gridspec_kw={'height_ratios': [3, 1]}
        # height_ratios: top plot is 3x taller than bottom heatmap row
    )
    # ax_bar  = top subplot — bar chart of conflicts per set
    # ax_heat = bottom subplot — color heatmap strip

    fig.suptitle(
        f'Conv-BTB: Per-Set Conflict Count — {s} Sets\n'
        f'(trace: server_001, 50M warmup + 50M simulation instructions)',
        fontsize=13, fontweight='bold'
    )

    # ── TOP PLOT: Bar chart ───────────────────────────────────────────
    # Colors: use a colormap so hot sets (many conflicts) appear red/orange
    # and cold sets (few conflicts) appear blue/purple

    max_c = max(conflicts) if max(conflicts) > 0 else 1
    # Avoid division by zero if all conflicts are 0

    # Normalize conflicts to [0, 1] range for colormap
    norm_conflicts = [c / max_c for c in conflicts]
    # e.g. if max=5000, then 2500 → 0.5, 5000 → 1.0, 0 → 0.0

    cmap = plt.cm.YlOrRd
    # YlOrRd = Yellow-Orange-Red colormap
    # Low values → yellow, high values → red
    # This visually matches intuition: red = hot = many conflicts

    bar_colors = [cmap(n) for n in norm_conflicts]
    # Apply colormap to each normalized value
    # Returns RGBA tuples: (red, green, blue, alpha)

    ax_bar.bar(
        set_indices,      # x-axis: set index numbers 0..511 or 0..1023
        conflicts,        # y-axis: conflict count for each set
        color=bar_colors, # color each bar based on its conflict count
        width=1.0,        # bar width = 1 (bars touch each other, no gaps)
        edgecolor='none'  # no border on each bar (cleaner look at this scale)
    )

    ax_bar.set_xlabel('Set Index', fontsize=12)
    ax_bar.set_ylabel('Number of Conflict Evictions', fontsize=12)
    ax_bar.set_title(
        f'Conflicts per individual set (partition 0) — {s} sets',
        fontsize=11
    )
    ax_bar.set_xlim(-1, s)
    # Set x-axis range to exactly cover our set indices
    # -1 gives a small margin on the left

    ax_bar.grid(True, axis='y', linestyle='--', alpha=0.5)
    # Grid lines only on y-axis (horizontal lines)
    # Helps read conflict counts from the chart

    # Annotate the hottest set
    hot_idx   = conflicts.index(max(conflicts))
    # Index of the set with maximum conflicts
    hot_value = conflicts[hot_idx]
    ax_bar.annotate(
        f'Set {hot_idx}\n{hot_value:,} conflicts',
        xy=(hot_idx, hot_value),
        # Arrow points TO this coordinate
        xytext=(hot_idx + s*0.05, hot_value * 0.95),
        # Arrow starts FROM this coordinate (offset from tip)
        fontsize=9,
        arrowprops=dict(arrowstyle='->', color='black', lw=1.5),
        ha='left'
    )

    # Add a colorbar legend on the right side of the bar chart
    sm = plt.cm.ScalarMappable(
        cmap=cmap,
        norm=mcolors.Normalize(vmin=0, vmax=max_c)
        # Normalize maps 0..max_c onto the colormap
    )
    sm.set_array([])
    # Required by matplotlib even though we don't use the array directly
    cbar = plt.colorbar(sm, ax=ax_bar, fraction=0.02, pad=0.01)
    cbar.set_label('Conflict count', fontsize=10)

    # ── BOTTOM PLOT: 1D Heatmap strip ────────────────────────────────
    # This gives an at-a-glance view of conflict distribution
    # Each set is one pixel-wide, colored by conflict intensity
    import numpy as np
    heat_data = np.array(conflicts).reshape(1, -1)
    # reshape(1, -1) = make it a 1-row matrix
    # -1 means "figure out the column count automatically" = s columns
    # Required because imshow() expects a 2D array

    im = ax_heat.imshow(
        heat_data,
        aspect='auto',
        # auto = stretch the image to fill the axes area
        cmap='YlOrRd',
        # Same colormap as bar chart for consistency
        interpolation='nearest'
        # nearest = no smoothing between pixels
        # This shows crisp boundaries between sets
    )
    ax_heat.set_xlabel('Set Index', fontsize=11)
    ax_heat.set_yticks([])
    # Remove y-axis ticks (only one row, no y-axis needed)
    ax_heat.set_title('Conflict intensity heatmap (red = most conflicts)', fontsize=10)

    plt.colorbar(im, ax=ax_heat, fraction=0.02, pad=0.01)

    # ── Save figure ──────────────────────────────────────────────────
    plt.tight_layout()
    # Automatically adjust spacing so titles/labels don't overlap

    out_path = os.path.expanduser(f'~/conflict_heatmap_{s}sets.png')
    plt.savefig(out_path, dpi=150, bbox_inches='tight')
    # dpi=150 = 150 dots per inch (high quality)
    # bbox_inches='tight' = don't clip labels at edges

    print(f"  ✓ Plot saved: {out_path}")
    plt.close()
    # Close figure to free memory before plotting next size

print("\n✓ All plots saved!")
print("Windows paths:")
for s in set_sizes:
    print(f"  \\\\wsl$\\Ubuntu\\home\\tusha\\conflict_heatmap_{s}sets.png")
