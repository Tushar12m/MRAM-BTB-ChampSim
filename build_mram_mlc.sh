#!/bin/bash
CHAMPSIM_DIR=~/ChampSim-master-BTBX
SET_SIZES=(512 1024 2048 4096)
# Professor specified: min set size 512 for MRAM

cd $CHAMPSIM_DIR

if [ ! -f "btb/convBTB_mlc.btb" ]; then
    echo "ERROR: btb/convBTB_mlc.btb not found. Run Python script first."
    exit 1
fi

echo "Building MRAM MLC CSM binaries (16 ways, soft+hard)..."
echo ""

for SETS in "${SET_SIZES[@]}"; do
    echo "=== Building MLC $SETS sets ==="

    cp btb/convBTB_mlc.btb btb/convBTB.btb

    # Set size AND ways = 16 (double the SLC 8 ways)
    sed -i "s/btb_partition\[0\]\.init_btb([0-9]\+, [0-9]\+)/btb_partition[0].init_btb($SETS, 16)/" \
        btb/convBTB.btb

    echo "Partition config:"
    grep "init_btb" btb/convBTB.btb | grep -v "//"
    # Should show: btb_partition[0].init_btb(512, 16);  ← 16 ways!
    #              btb_partition[1].init_btb(64, 1);

    make clean > /dev/null 2>&1
    ./build_champsim.sh hashed_perceptron convBTB \
        no next_line spp_dev no lru 1 2>&1 | tail -4

    BINARY="bin/hashed_perceptron-convBTB-no-next_line-spp_dev-no-lru-1core"
    if [ -f "$BINARY" ]; then
        mv $BINARY bin/champsim_mlc_${SETS}sets
        echo "✓ Built: bin/champsim_mlc_${SETS}sets"
    else
        echo "✗ FAILED for $SETS"
        make 2>&1 | grep "error:" | head -5
    fi
    echo ""
done

cp btb/convBTB.btb.clean_backup btb/convBTB.btb
echo "✓ Restored convBTB.btb"
echo ""
echo "=== MLC Binaries ==="
ls -la bin/champsim_mlc_*
