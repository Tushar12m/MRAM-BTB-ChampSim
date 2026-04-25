#!/bin/bash

CHAMPSIM_DIR=~/ChampSim-master-BTBX
TRACE_DIR=$CHAMPSIM_DIR/dpc3_traces/ipc1_public
RESULTS_DIR=~/convbtb_results
MAX_PARALLEL=4

SET_SIZES=(64 128 256 512 1024 2048 4096)
TRACES=($(ls $TRACE_DIR | grep "^server_"))

for SETS in "${SET_SIZES[@]}"; do
    mkdir -p $RESULTS_DIR/sets_${SETS}
    JOBS=0
    
    for TRACE in "${TRACES[@]}"; do
        TRACE_BASE="${TRACE%.champsimtrace.xz}"
        RESULT_FILE=$RESULTS_DIR/sets_${SETS}/${TRACE_BASE}.txt
        
        if [ -f "$RESULT_FILE" ] && [ -s "$RESULT_FILE" ]; then
            continue
        fi
        
        echo "Starting: Sets=$SETS, Trace=$TRACE_BASE"
        
        # Run using the EXACT binary we just compiled
        $CHAMPSIM_DIR/bin/champsim_convBTB_${SETS}sets \
            -warmup_instructions 10000000 \
            -simulation_instructions 50000000 \
            -traces $TRACE_DIR/$TRACE \
            > $RESULT_FILE 2>&1 &
            
        JOBS=$((JOBS + 1))
        if [ $JOBS -ge $MAX_PARALLEL ]; then
            wait
            JOBS=0
        fi
    done
    wait
done

echo "ALL SIMULATIONS COMPLETE"
