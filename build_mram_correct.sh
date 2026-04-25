#!/bin/bash

# ============================================================
# Build MRAM BTB binaries for set sizes 512 to 4096
# 8 ways per set, +3 cycle write latency
# Min set size = 512 as professor specified
# ============================================================

CHAMPSIM_DIR=~/ChampSim-master-BTBX
SET_SIZES=(512 1024 2048 4096) 
# Only these 4 because:
#   - Professor specified minimum 512
#   - MRAM density advantage only meaningful at larger sizes
#   - Smaller sizes are better served by SRAM (lower write latency)

cd $CHAMPSIM_DIR

# Verify the MRAM file exists and has our modifications
if [ ! -f "btb/convBTB_mram.btb" ]; then
    echo "ERROR: convBTB_mram.btb not found. Run Step 2 first."
    exit 1
fi

echo "Verifying convBTB_mram.btb has MRAM modifications..."
CHECKS=$(grep -c "MRAM_WRITE_LATENCY\|mram_total_penalty" btb/convBTB_mram.btb)
echo "  MRAM-related lines found: $CHECKS (need at least 4)"
if [ "$CHECKS" -lt 4 ]; then
    echo "ERROR: convBTB_mram.btb doesn't have required modifications"
    exit 1
fi
echo "  ✓ File looks correct"
echo ""

echo "Building MRAM binaries (512 to 4096 sets, 8 ways)..."
echo ""

for SETS in "${SET_SIZES[@]}"; do
    echo "=============================="
    echo "Building: $SETS sets, 8 ways"
    echo "=============================="

    # STEP A: Copy MRAM instrumented file as the active BTB file
    # build_champsim.sh always reads btb/convBTB.btb
    # So we copy our MRAM version there before each build
    cp btb/convBTB_mram.btb btb/convBTB.btb
    # Why copy instead of using directly?
    # Because build_champsim.sh does: cp btb/${BTB}.btb btb/btb.cc
    # where BTB="convBTB" — it always uses the name "convBTB.btb"

    # STEP B: Inject the target set size using sed
    # We search for init_btb(ANY_NUMBER, ANY_NUMBER) for partition 0
    # and replace with init_btb($SETS, 8)
    # Using [0-9]\+ for BOTH arguments handles any existing value
    sed -i "s/btb_partition\[0\]\.init_btb([0-9]\+, [0-9]\+)/btb_partition[0].init_btb($SETS, 8)/" \
        btb/convBTB.btb
    # \[ and \] escape brackets (special in sed regex)
    # \. escapes the dot
    # [0-9]\+ matches one or more digits (any number)
    # This replaces whatever was there with SETS and ways=8

    # Verify the sed worked
    echo "Partition config after injection:"
    grep "init_btb" btb/convBTB.btb | grep -v "//"
    # Should show:
    #   btb_partition[0].init_btb(512, 8);  ← changes per iteration
    #   btb_partition[1].init_btb(64, 1);   ← always stays

    # STEP C: Force complete rebuild
    make clean > /dev/null 2>&1
    # Deletes all compiled .o object files
    # Forces the compiler to recompile btb/btb.cc from our modified source
    # WITHOUT this: make sees unchanged timestamps and reuses old objects
    # The old object might have a different set size compiled in

    # STEP D: Build the binary
    echo "Building..."
    ./build_champsim.sh hashed_perceptron convBTB \
        no next_line spp_dev no lru 1 2>&1 | tail -5
    # Arguments (same as all previous tasks for consistency):
    #   hashed_perceptron = branch direction predictor
    #   convBTB           = BTB implementation (reads btb/convBTB.btb)
    #   no                = no L1I prefetcher
    #   next_line         = L1D next-line prefetcher
    #   spp_dev           = L2C SPP prefetcher
    #   no                = no LLC prefetcher
    #   lru               = LRU LLC replacement
    #   1                 = single core
    # 2>&1 | tail -5: show last 5 lines (success/failure message)

    # STEP E: Rename binary with descriptive name
    BINARY="bin/hashed_perceptron-convBTB-no-next_line-spp_dev-no-lru-1core"
    if [ -f "$BINARY" ]; then
        mv $BINARY bin/champsim_mram_${SETS}sets
        # mv = rename the file
        # New name encodes exactly what this binary is:
        # champsim_mram = MRAM BTB with write penalty
        # 512sets = partition 0 has 512 sets
        echo "✓ Built: bin/champsim_mram_${SETS}sets"
    else
        echo "✗ BUILD FAILED for $SETS sets"
        # Show actual error
        make 2>&1 | grep "error:" | head -5
    fi
    echo ""
done

# Restore original clean file
# This is important so that subsequent tasks (like Task 5 for MLC)
# start from the unmodified convBTB.btb
cp btb/convBTB.btb.clean_backup btb/convBTB.btb
echo "✓ Restored original convBTB.btb"

echo ""
echo "=== Build Summary ==="
ls -la bin/champsim_mram_* 2>/dev/null || echo "No MRAM binaries found!"
