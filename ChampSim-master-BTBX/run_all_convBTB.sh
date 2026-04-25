#!/bin/bash

# Configuration Variables
CHAMPSIM_DIR=~/ChampSim-master-BTBX
TRACE_DIR=$CHAMPSIM_DIR/dpc3_traces/ipc1_public
RESULTS_DIR=~/convbtb_results
WARMUP=10000000
SIMULATION=50000000
MAX_PARALLEL=4 # Run 4 traces simultaneously
SET_SIZES=(64 128 256 512 1024 2048 4096)

mkdir -p $RESULTS_DIR

# Get only the server traces into an array
TRACES=($(ls $TRACE_DIR | grep "^server_"))
echo "Found ${#TRACES[@]} server traces."

# Phase 1: Compile all 7 Binaries FIRST
echo "Phase 1: Compiling all 7 ConvBTB Binaries..."
cd $CHAMPSIM_DIR

for SETS in "${SET_SIZES[@]}"; do
    # Temporarily copy our modified file into the main btb folder so the compiler sees it
    cp btb/convBTB_experiments/convBTB_${SETS}sets.btb btb/convBTB.btb
    
    echo "Compiling for ${SETS} sets..."
    # Build it. The output binary will be named hashed_perceptron-convBTB...
    ./build_champsim.sh hashed_perceptron convBTB no next_line spp_dev no lru 1 > /dev/null 2>&1
    
    # Rename the binary so it doesn't get overwritten by the next loop
    mv bin/hashed_perceptron-convBTB-no-next_line-spp_dev-no-lru-1core bin/champsim_convBTB_${SETS}sets
done

echo "Compilation complete!"
echo "----------------------------------------"

# Phase 2: Run the Simulations
for SETS in "${SET_SIZES[@]}"; do
    echo "Starting simulations for $SETS sets..."
    mkdir -p $RESULTS_DIR/sets_${SETS}
    JOBS=0
    
    for TRACE in "${TRACES[@]}"; do
        RESULT_FILE=$RESULTS_DIR/sets_${SETS}/${TRACE%.champsimtrace.xz}.txt
        
        # Skip if we already finished this one (useful if your computer crashes halfway!)
        if [ -f "$RESULT_FILE" ]; then
            continue
        fi
        
        # Run the simulation in the background using the specific binary we compiled
        $CHAMPSIM_DIR/bin/champsim_convBTB_${SETS}sets \
            -warmup_instructions $WARMUP \
            -simulation_instructions $SIMULATION \
            -traces $TRACE_DIR/$TRACE \
            > $RESULT_FILE 2>&1 &
            
        JOBS=$((JOBS + 1))
        
        # If we hit 4 running jobs, wait for them to finish before launching more
        if [ $JOBS -ge $MAX_PARALLEL ]; then
            wait
            JOBS=0
            echo "Finished a batch of 4 for $SETS sets..."
        fi
    done
    # Wait for any stragglers in the current set size
    wait 
    echo "Completed all traces for $SETS sets!"
done

echo "ALL EXPERIMENTS COMPLETE!"
