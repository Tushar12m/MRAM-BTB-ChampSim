#!/bin/bash
CHAMPSIM_DIR=~/ChampSim-master-BTBX
SET_SIZES=(64 128 256)

cd $CHAMPSIM_DIR

if [ ! -f "btb/convBTB_mram.btb" ]; then
    echo "ERROR: convBTB_mram.btb not found"
    exit 1
fi

for SETS in "${SET_SIZES[@]}"; do
    echo "Building MRAM $SETS sets..."
    
    cp btb/convBTB_mram.btb btb/convBTB.btb
    
    sed -i "s/btb_partition\[0\]\.init_btb([0-9]\+, [0-9]\+)/btb_partition[0].init_btb($SETS, 8)/" \
        btb/convBTB.btb
    # Note: [0-9]\+ for BOTH the sets number AND ways number
    # This handles whatever number is currently there
    
    echo "Partition config:"
    grep "init_btb" btb/convBTB.btb | grep -v "//"
    
    make clean > /dev/null 2>&1
    ./build_champsim.sh hashed_perceptron convBTB \
        no next_line spp_dev no lru 1 2>&1 | tail -3
    
    BINARY="bin/hashed_perceptron-convBTB-no-next_line-spp_dev-no-lru-1core"
    if [ -f "$BINARY" ]; then
        mv $BINARY bin/champsim_mram_${SETS}sets
        echo "✓ Built: champsim_mram_${SETS}sets"
    else
        echo "✗ FAILED for $SETS"
        make 2>&1 | grep "error:" | head -3
    fi
    echo ""
done

cp btb/convBTB.btb.clean_backup btb/convBTB.btb
echo "Done"
ls -la bin/champsim_mram_64sets bin/champsim_mram_128sets bin/champsim_mram_256sets
