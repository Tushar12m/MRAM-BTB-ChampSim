#!/bin/bash

CHAMPSIM_DIR=~/ChampSim-master-BTBX
cd $CHAMPSIM_DIR

# 1. Back up the original file just in case
cp btb/convBTB.btb btb/convBTB.btb.backup

SET_SIZES=(64 128 256 512 1024 2048 4096)

for SETS in "${SET_SIZES[@]}"; do
    echo "====================================="
    echo "Compiling ConvBTB with $SETS sets..."
    echo "====================================="
    
    # 2. Restore from backup to guarantee a clean slate
    cp btb/convBTB.btb.backup btb/convBTB.btb
    
    # 3. Aggressively modify the C++ code using sed
    sed -i "s/btb_partition\[0\].init_btb([0-9]\+, 7);/btb_partition[0].init_btb(${SETS}, 7);/" btb/convBTB.btb
    
    # 4. Optional: Modify the print statement so the log files are accurate
    sed -i "s/std::cout << \"Basic BTB sets: \" << BASIC_BTB_SETS/std::cout << \"Basic BTB sets: \" << ${SETS}/" btb/convBTB.btb
    
    # 5. FORCE a clean build. This is what went wrong last time.
    make clean > /dev/null 2>&1
    ./build_champsim.sh hashed_perceptron convBTB no next_line spp_dev no lru 1
    
    # 6. Move the newly minted binary to a safe name
    mv bin/hashed_perceptron-convBTB-no-next_line-spp_dev-no-lru-1core bin/champsim_convBTB_${SETS}sets
    
    echo "Finished compiling $SETS sets."
done

# Restore the original file
cp btb/convBTB.btb.backup btb/convBTB.btb
echo "All binaries successfully compiled!"
