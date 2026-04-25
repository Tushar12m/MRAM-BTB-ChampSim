#!/bin/bash

# ============================================================
# Build 7 MRAM BTB binaries, one per set size
# Each binary has the +3 cycle write latency penalty
# ============================================================

CHAMPSIM_DIR=~/ChampSim-master-BTBX
SET_SIZES=(64 128 256)
# Same 7 set sizes as Task 1
# Professor said "double the capacity" meaning MRAM can afford
# more sets, but we use same range for fair comparison in plots

cd $CHAMPSIM_DIR
# Must be in ChampSim directory for relative paths to work

# Save the MRAM-instrumented file as our base for this task
if [ ! -f "btb/convBTB_mram.btb" ]; then
    echo "ERROR: btb/convBTB_mram.btb not found!"
    echo "Run the Python creation script first"
    exit 1
fi

echo "Building MRAM BTB binaries..."
echo ""

for SETS in "${SET_SIZES[@]}"; do
    echo "=============================="
    echo "Building MRAM: $SETS sets"
    echo "=============================="

    # STEP A: Copy MRAM instrumented file as active BTB
    cp btb/convBTB_mram.btb btb/convBTB.btb
    # build_champsim.sh reads btb/convBTB.btb
    # So we copy our MRAM version there before building

    # STEP B: Inject target set size
   sed -i "s/btb_partition\[0\]\.init_btb([0-9]\+, 8)/btb_partition[0].init_btb($SETS, 8)/" \ 
        btb/convBTB.btb
    # Same sed command as Task 1
    # Changes the number inside init_btb(NUMBER, 7) to $SETS

    # Verify the change
    echo "Partition config:"
    grep "init_btb" btb/convBTB.btb | grep -v "//"

    # STEP C: Force clean build
    make clean > /dev/null 2>&1
    # Deletes all .o object files
    # Forces complete recompilation from modified source
    # Without this, make might skip recompiling and use old binary

    # STEP D: Build
    echo "Building..."
    ./build_champsim.sh hashed_perceptron convBTB \
        no next_line spp_dev no lru 1 2>&1 | tail -4

    # STEP E: Rename with descriptive name
    BINARY="bin/hashed_perceptron-convBTB-no-next_line-spp_dev-no-lru-1core"
    if [ -f "$BINARY" ]; then
        mv $BINARY bin/champsim_mram_${SETS}sets
        echo "✓ Built: bin/champsim_mram_${SETS}sets"
    else
        echo "✗ BUILD FAILED for $SETS sets"
        make 2>&1 | grep "error:" | head -5
    fi
    echo ""
done

# Restore clean convBTB.btb
cp btb/convBTB.btb.clean_backup btb/convBTB.btb
echo "✓ Restored original convBTB.btb"
echo ""
echo "=== All MRAM binaries built ==="
ls -la bin/champsim_mram_* 2>/dev/null || echo "No MRAM binaries found!"
