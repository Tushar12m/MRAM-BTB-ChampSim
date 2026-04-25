#!/bin/bash

# ============================================================
# Build MRAM SLC Variable Latency binaries
# Each binary has a different write latency based on set size:
#   512  sets → latency 3 (set by runtime check in initialize_btb)
#   1024 sets → latency 4
#   2048 sets → latency 5
#   4096 sets → latency 6
#
# The latency is NOT hardcoded in each binary — it is determined
# at RUNTIME by reading btb_partition[0].numSets after init_btb()
# This elegant design means one source file handles all cases
# ============================================================

CHAMPSIM_DIR=~/ChampSim-master-BTBX
SET_SIZES=(512 1024 2048 4096)
EXPECTED_LATENCIES=(3 4 5 6)
# Parallel arrays: SET_SIZES[i] should use EXPECTED_LATENCIES[i]

cd $CHAMPSIM_DIR

if [ ! -f "btb/convBTB_mram_varlatency.btb" ]; then
    echo "ERROR: btb/convBTB_mram_varlatency.btb not found!"
    echo "Run the Python creation script first."
    exit 1
fi

echo "Building MRAM Variable Latency binaries..."
echo ""

for idx in "${!SET_SIZES[@]}"; do
    SETS=${SET_SIZES[$idx]}
    EXPECTED_LAT=${EXPECTED_LATENCIES[$idx]}

    echo "=============================="
    echo "Building: $SETS sets (expected latency: $EXPECTED_LAT)"
    echo "=============================="

    # STEP A: Copy MRAM variable latency file as active BTB
    # build_champsim.sh reads btb/convBTB.btb — we copy our file there
    cp btb/convBTB_mram_varlatency.btb btb/convBTB.btb

    # STEP B: Inject the set size using sed
    # Changes btb_partition[0].init_btb(ANY_NUMBER, ANY_NUMBER)
    # to btb_partition[0].init_btb(SETS, 8)
    # The latency (3/4/5/6) is NOT sed'd — it is determined at runtime
    # by the if-else chain we added in initialize_btb()
    sed -i "s/btb_partition\[0\]\.init_btb([0-9]\+, [0-9]\+)/btb_partition[0].init_btb($SETS, 8)/" \
        btb/convBTB.btb

    # Verify sed worked
    echo "Partition config after sed:"
    grep "init_btb" btb/convBTB.btb | grep -v "//"
    # Should show btb_partition[0].init_btb(SETS, 8)

    # STEP C: Force clean build
    # Without make clean, make reuses old .o files even if source changed
    # With make clean, everything is recompiled from our modified source
    make clean > /dev/null 2>&1

    # STEP D: Build
    echo "Building..."
    ./build_champsim.sh hashed_perceptron convBTB \
        no next_line spp_dev no lru 1 2>&1 | tail -4

    # STEP E: Rename binary
    BINARY="bin/hashed_perceptron-convBTB-no-next_line-spp_dev-no-lru-1core"
    DEST="bin/champsim_mram_varlat_${SETS}sets"

    if [ -f "$BINARY" ]; then
        mv $BINARY $DEST
        echo "✓ Built: $DEST"

        # STEP F: Quick verification — run with --help or check binary exists
        if [ -x "$DEST" ]; then
            echo "  Binary is executable ✓"
            echo "  Expected runtime latency: $EXPECTED_LAT cycles"
        fi
    else
        echo "✗ BUILD FAILED for $SETS sets"
        make 2>&1 | grep "error:" | head -5
    fi
    echo ""
done

# Restore clean convBTB.btb
cp btb/convBTB.btb.clean_backup btb/convBTB.btb
echo "✓ Restored clean convBTB.btb"

echo ""
echo "=== All MRAM Variable Latency Binaries ==="
ls -la bin/champsim_mram_varlat_* 2>/dev/null || echo "None found!"
