#!/bin/bash

CHAMPSIM_DIR=~/ChampSim-master-BTBX
SET_SIZES=(64 128 256 512 1024 2048 4096)

cd $CHAMPSIM_DIR

echo "Building conflict-instrumented binaries..."
echo ""

for SETS in "${SET_SIZES[@]}"; do
    echo "=============================="
    echo "Building for $SETS sets..."
    echo "=============================="
    
    # Start from conflict-instrumented file
    cp btb/convBTB_conflict.btb btb/convBTB.btb
    
    # Change partition 0 set size
    # Keep partition 1 at 64 always (secondary partition)
    sed -i "s/btb_partition\[0\]\.init_btb([0-9]\+, 7)/btb_partition[0].init_btb($SETS, 7)/" \
        btb/convBTB.btb
    
    # Verify change
    echo "Partition config:"
    grep "init_btb" btb/convBTB.btb | grep -v "//"
    
    # Force clean build
    make clean > /dev/null 2>&1
    ./build_champsim.sh hashed_perceptron convBTB \
        no no no no lru 1 2>&1 | tail -5
    
    if [ -f "bin/hashed_perceptron-convBTB-no-no-no-no-lru-1core" ]; then
        mv bin/hashed_perceptron-convBTB-no-no-no-no-lru-1core \
           bin/champsim_conflict_${SETS}sets
        echo "✓ Built: bin/champsim_conflict_${SETS}sets"
    else
        echo "✗ BUILD FAILED for $SETS sets!"
    fi
    echo ""
done

# Restore backup as convBTB.btb
cp btb/convBTB.btb.clean_backup btb/convBTB.btb
echo ""
echo "=== All builds complete ==="
ls -la bin/champsim_conflict_*
