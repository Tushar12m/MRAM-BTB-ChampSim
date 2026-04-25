import re        # regular expressions for pattern matching
import os        # for path operations

results_dir = os.path.expanduser('~/task3_results')
# expanduser replaces ~ with /home/tusha

set_sizes = [512, 1024]
# We process both result files

for s in set_sizes:
    fname = f'{results_dir}/persetconflict_{s}sets.txt'
    # f-string: f'...' lets you embed variables inside {}
    # For s=512: fname = '/home/tusha/task3_results/persetconflict_512sets.txt'

    csv_out = os.path.expanduser(f'~/conflict_per_set_{s}.csv')
    # Output CSV path: ~/conflict_per_set_512.csv or ~/conflict_per_set_1024.csv

    print(f"\nProcessing: {fname}")

    # Check the file exists
    if not os.path.exists(fname):
        print(f"  ERROR: File not found — did the simulation run successfully?")
        continue
    # continue = skip to next iteration of the for loop

    with open(fname) as f:
        content = f.read()
    # Read entire file as one string

    # ── Check the report markers exist ──────────────────────────────
    if '[PERSETCONFLICT] BEGIN_REPORT' not in content:
        print("  ERROR: BEGIN_REPORT marker not found")
        print("  The simulation may not have printed conflict data")
        print("  Check if print_persetconflict_report() was called in main.cc")
        continue

    if '[PERSETCONFLICT] END_REPORT' not in content:
        print("  WARNING: END_REPORT marker missing — simulation may have crashed")

    # ── Extract partition 0 data ─────────────────────────────────────
    # We only want partition 0 (the main BTB partition)
    # Partition 1 is the tiny 64-set secondary partition

    # Pattern explanation:
    # \[PERSETCONFLICT\]  = literal [PERSETCONFLICT]
    #                       (brackets escaped with \ because they're special in regex)
    # \s+                 = one or more whitespace characters
    # partition=0         = literal text — only partition 0
    # \s+set=             = whitespace then "set="
    # (\d+)               = capture group: one or more digits → this is the set index
    # \s+conflicts=       = whitespace then "conflicts="
    # (\d+)               = capture group: one or more digits → this is the count
    pattern = r'\[PERSETCONFLICT\]\s+partition=0\s+set=(\d+)\s+conflicts=(\d+)'

    matches = re.findall(pattern, content)
    # re.findall returns a list of all matches
    # Each match is a tuple: ('set_index_string', 'conflicts_string')
    # e.g. [('0', '847'), ('1', '1203'), ('2', '0'), ...]

    print(f"  Found {len(matches)} set entries for partition 0")

    if len(matches) == 0:
        print("  ERROR: No data found — check the [PERSETCONFLICT] output format")
        continue

    # ── Compute statistics before writing ───────────────────────────
    conflicts_list = [int(m[1]) for m in matches]
    # List comprehension: for each match tuple, take element [1] (conflicts)
    # and convert from string to integer
    # Result: [847, 1203, 0, 2891, ...]

    total    = sum(conflicts_list)
    max_conf = max(conflicts_list)
    min_conf = min(conflicts_list)
    avg_conf = total / len(conflicts_list)
    # Simple statistics for verification

    # Find which set had the most conflicts
    max_set  = conflicts_list.index(max_conf)
    # .index() returns the position of the first occurrence of max_conf
    # This is the set index with the most evictions

    # Count how many sets had zero conflicts
    zero_sets = sum(1 for c in conflicts_list if c == 0)
    # Generator expression: for each c in conflicts_list, if c==0, yield 1
    # sum() adds up all the 1s = count of zero-conflict sets

    print(f"  Total conflicts: {total:,}")
    # :, format spec adds comma thousands separators: 1234567 → 1,234,567
    print(f"  Average per set: {avg_conf:.2f}")
    # :.2f = format as float with 2 decimal places
    print(f"  Max conflicts:   {max_conf:,} (set {max_set})")
    print(f"  Min conflicts:   {min_conf}")
    print(f"  Zero-conflict sets: {zero_sets} / {len(matches)}")

    # ── Write the CSV ────────────────────────────────────────────────
    with open(csv_out, 'w') as f:
        f.write("set_index,conflicts\n")
        # Write the header row first

        for set_idx_str, conflicts_str in matches:
            # Unpack each tuple: set_idx_str='0', conflicts_str='847'
            f.write(f"{set_idx_str},{conflicts_str}\n")
            # Write one row per set: e.g. "0,847\n"

    print(f"  ✓ CSV written: {csv_out}")

print("\nAll CSVs generated!")
print("Files created:")
for s in set_sizes:
    path = os.path.expanduser(f'~/conflict_per_set_{s}.csv')
    if os.path.exists(path):
        # Count lines to verify
        with open(path) as f:
            lines = f.readlines()
        print(f"  {path} — {len(lines)-1} data rows (+ 1 header)")
        # -1 because header line doesn't count as data
