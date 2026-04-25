#!/bin/bash

# ============================================================
# Build 7 SRAM Conv-BTB binaries with 8 ways
# Same as Task 1 build but partition 0 uses assoc=8
# ============================================================

CHAMPSIM_DIR=~/ChampSim-master-BTBX
SET_SIZES=(64 128 256 512 1024 2048 4096)

cd $CHAMPSIM_DIR

if [ ! -f "btb/convBTB_8way.btb" ]; then
    echo "ERROR: btb/convBTB_8way.btb not found!"
    echo "Run Step 1 first"
    exit 1
fi

echo "Building SRAM 8-way binaries..."
echo ""

for SETS in "${SET_SIZES[@]}"; do
    echo "=============================="
    echo "Building SRAM 8-way: $SETS sets"
    echo "=============================="

    # Copy 8-way version as active BTB
    cp btb/convBTB_8way.btb btb/convBTB.btb

    # Inject set size — notice we search for , 8) now
    sed -i "s/btb_partition\[0\]\.init_btb([0-9]\+, 8)/btb_partition[0].init_btb($SETS, 8)/" \
        btb/convBTB.btb

    # Verify
    echo "Partition config:"
    grep "init_btb" btb/convBTB.btb | grep -v "//"

    # Force clean build
    make clean > /dev/null 2>&1

    # Build
    echo "Building..."
    ./build_champsim.sh hashed_perceptron convBTB \
        no next_line spp_dev no lru 1 2>&1 | tail -4

    # Rename binary with 8way in name to distinguish from 7-way
    BINARY="bin/hashed_perceptron-convBTB-no-next_line-spp_dev-no-lru-1core"
    if [ -f "$BINARY" ]; then
        mv $BINARY bin/champsim_sram8way_${SETS}sets
        echo "✓ Built: bin/champsim_sram8way_${SETS}sets"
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
echo "=== All SRAM 8-way binaries ==="
ls -la bin/champsim_sram8way_*
