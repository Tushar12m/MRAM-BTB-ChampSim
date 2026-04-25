#!/bin/bash
CHAMPSIM_DIR=~/ChampSim-master-BTBX
SET_SIZES=(512 1024 2048 4096)
EXPECTED_LATENCIES=(1 2 3 4)

cd $CHAMPSIM_DIR

if [ ! -f "btb/convBTB_sram_varlatency.btb" ]; then
    echo "ERROR: convBTB_sram_varlatency.btb not found"
    exit 1
fi

echo "Building SRAM Variable Latency binaries..."

for idx in "${!SET_SIZES[@]}"; do
    SETS=${SET_SIZES[$idx]}
    EXPECTED_LAT=${EXPECTED_LATENCIES[$idx]}
    echo "=== $SETS sets (expected latency: +$EXPECTED_LAT) ==="

    cp btb/convBTB_sram_varlatency.btb btb/convBTB.btb
    sed -i "s/btb_partition\[0\]\.init_btb([0-9]\+, [0-9]\+)/btb_partition[0].init_btb($SETS, 8)/" \
        btb/convBTB.btb

    echo "Partition config:"
    grep "init_btb" btb/convBTB.btb | grep -v "//"

    make clean > /dev/null 2>&1
    ./build_champsim.sh hashed_perceptron convBTB \
        no next_line spp_dev no lru 1 2>&1 | tail -3

    BINARY="bin/hashed_perceptron-convBTB-no-next_line-spp_dev-no-lru-1core"
    if [ -f "$BINARY" ]; then
        mv $BINARY bin/champsim_sram_varlat_${SETS}sets
        echo "✓ Built: champsim_sram_varlat_${SETS}sets"
    else
        echo "✗ FAILED"
        make 2>&1 | grep "error:" | head -3
    fi
    echo ""
done

cp btb/convBTB.btb.clean_backup btb/convBTB.btb
echo "✓ Restored clean convBTB.btb"
echo ""
echo "=== SRAM Variable Latency Binaries ==="
ls bin/champsim_sram_varlat_*
