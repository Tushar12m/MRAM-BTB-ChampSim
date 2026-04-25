#!/bin/bash

CHAMPSIM_DIR=~/ChampSim-master-BTBX
TRACE_DIR=$CHAMPSIM_DIR/dpc3_traces/ipc1_public
TRACE=server_001.champsimtrace.xz
RESULTS_DIR=~/conflict_results
SET_SIZES=(64 128 256 512 1024 2048 4096)

mkdir -p $RESULTS_DIR

echo "Running conflict experiments on server_001..."
echo ""

for SETS in "${SET_SIZES[@]}"; do
    echo "Running $SETS sets..."
    
    $CHAMPSIM_DIR/bin/champsim_conflict_${SETS}sets \
        -warmup_instructions 50000000 \
        -simulation_instructions 50000000 \
        -traces $TRACE_DIR/$TRACE \
        > $RESULTS_DIR/conflicts_${SETS}sets.txt 2>&1
    
    echo "=== $SETS sets conflict results ==="
    grep "\[CONFLICT\]" $RESULTS_DIR/conflicts_${SETS}sets.txt
    echo ""
done

echo "ALL EXPERIMENTS DONE!"
