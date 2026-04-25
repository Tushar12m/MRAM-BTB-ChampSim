#!/bin/bash

SRC=~/ChampSim-master-BTBX/btb/convBTB.btb
OUT=~/ChampSim-master-BTBX/btb/convBTB_conflict.btb

echo "Creating conflict-instrumented BTB file..."

python3 << 'PYEOF'
import re

with open('/root/ChampSim-master-BTBX/btb/convBTB.btb', 'r') as f:
    content = f.read()

# Edit 1: Add conflict tracking variables after numIndexBits in BTB struct
old1 = '        uint32_t numIndexBits;\n\n    BTB () {}'
new1 = '''        uint32_t numIndexBits;
        // CONFLICT TRACKING VARIABLES
        uint64_t total_conflicts = 0;
        std::vector<uint64_t> per_set_conflicts;

    BTB () {}'''
content = content.replace(old1, new1)

# Edit 2: Initialize conflict counters in init_btb
old2 = '        numIndexBits = (uint32_t) log2((double)Sets);\n    }'
new2 = '''        numIndexBits = (uint32_t) log2((double)Sets);
        // Initialize conflict counters
        total_conflicts = 0;
        per_set_conflicts.assign(Sets, 0);
    }'''
content = content.replace(old2, new2, 1)  # only replace first occurrence

# Edit 3: Count conflict at eviction point (line with erase begin)
old3 = '''                if (theBTB[idx].size() >= assoc) {
                        theBTB[idx].erase(theBTB[idx].begin());
                }'''
new3 = '''                if (theBTB[idx].size() >= assoc) {
                        total_conflicts++;
                        per_set_conflicts[idx]++;
                        theBTB[idx].erase(theBTB[idx].begin());
                }'''
content = content.replace(old3, new3)

# Edit 4: Add print_conflict_report function before O3_CPU::initialize_btb
print_func = '''void print_conflict_report() {
    uint64_t grand_total = 0;
    for (int p = 0; p < NUM_BTB_PARTITIONS; p++) {
        uint64_t t = btb_partition[p].total_conflicts;
        uint32_t n = btb_partition[p].numSets;
        grand_total += t;
        uint64_t mx = 0;
        int mx_set = 0;
        uint64_t mn = UINT64_MAX;
        for (uint32_t i = 0; i < n; i++) {
            uint64_t c = btb_partition[p].per_set_conflicts[i];
            if (c > mx) { mx = c; mx_set = i; }
            if (c < mn)   mn = c;
        }
        double avg = (n > 0) ? (double)t / n : 0.0;
        std::cout << "[CONFLICT] Partition=" << p
                  << " sets=" << n
                  << " total=" << t
                  << " avg_per_set=" << avg
                  << " max=" << mx
                  << " max_set=" << mx_set
                  << " min=" << mn
                  << std::endl;
    }
    std::cout << "[CONFLICT] GRAND_TOTAL=" << grand_total << std::endl;
}

'''
content = content.replace('void O3_CPU::initialize_btb() {',
                          print_func + 'void O3_CPU::initialize_btb() {')

with open('/root/ChampSim-master-BTBX/btb/convBTB_conflict.btb', 'w') as f:
    f.write(content)

print("✓ Created convBTB_conflict.btb")

# Verify edits
checks = [
    'total_conflicts = 0;',
    'per_set_conflicts.assign',
    'total_conflicts++;',
    'per_set_conflicts[idx]++;',
    'print_conflict_report',
    '[CONFLICT] GRAND_TOTAL='
]
for c in checks:
    found = c in content
    print(f"  {'✓' if found else '✗'} {c}")
PYEOF
