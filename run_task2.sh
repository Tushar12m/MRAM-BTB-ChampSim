#!/bin/bash
cd ~/ChampSim-master-BTBX

TRACE_DIR=$PWD/dpc3_traces/ipc1_public
TRACE=server_001.champsimtrace.xz
SET_SIZES=(64 128 256 512 1024 2048 4096)

echo "Starting Task 2: Conflict Profiling on $TRACE"
echo "------------------------------------------------"

for SETS in "${SET_SIZES[@]}"; do
    echo "Compiling and running $SETS sets..."
    
    # 1. Inject the set size into the code
    sed -i "s/btb_partition\[0\].init_btb([0-9]\+, 7);/btb_partition[0].init_btb(${SETS}, 7);/" btb/convBTB.btb
    
    # 2. Force clean build so the new C++ code is definitely used
    make clean > /dev/null 2>&1
    ./build_champsim.sh hashed_perceptron convBTB no next_line spp_dev no lru 1 > /dev/null 2>&1
    
    # 3. Run the simulation and grab ONLY the conflict report line
    ./bin/hashed_perceptron-convBTB-no-next_line-spp_dev-no-lru-1core \
        -warmup_instructions 50000000 \
        -simulation_instructions 50000000 \
        -traces $TRACE_DIR/$TRACE | grep "\[CONFLICT\]"
done
echo "------------------------------------------------"
echo "TASK 2 COMPLETE"
