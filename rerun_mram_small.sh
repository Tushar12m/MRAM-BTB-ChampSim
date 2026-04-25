#!/bin/bash
CHAMPSIM_DIR=~/ChampSim-master-BTBX
TRACE_DIR=$CHAMPSIM_DIR/dpc3_traces/ipc1_public
RESULTS_DIR=~/mram_results
SET_SIZES=(64 128 256)

# Delete old (wrong) result files for these set sizes
for SETS in "${SET_SIZES[@]}"; do
    echo "Clearing old results for sets_${SETS}..."
    rm -rf $RESULTS_DIR/sets_${SETS}
    mkdir -p $RESULTS_DIR/sets_${SETS}
done

TRACES=($(ls $TRACE_DIR | grep "^server_"))
echo "Running corrected simulations..."

for SETS in "${SET_SIZES[@]}"; do
    echo "=== $SETS sets ==="
    JOBS=0
    for TRACE in "${TRACES[@]}"; do
        TRACE_BASE="${TRACE%.champsimtrace.xz}"
        RESULT_FILE=$RESULTS_DIR/sets_${SETS}/${TRACE_BASE}.txt
        
        $CHAMPSIM_DIR/bin/champsim_mram_${SETS}sets \
            -warmup_instructions 50000000 \
            -simulation_instructions 50000000 \
            -traces $TRACE_DIR/$TRACE \
            > $RESULT_FILE 2>&1 &
        
        JOBS=$((JOBS + 1))
        if [ $JOBS -ge 4 ]; then wait; JOBS=0; fi
    done
    wait
    COUNT=$(ls $RESULTS_DIR/sets_${SETS}/ | wc -l)
    echo "  Done: $COUNT / ${#TRACES[@]}"
done

echo "All done!"

# Quick verification — values should now differ
echo ""
echo "=== MPKI verification (should all be DIFFERENT now) ==="
for SETS in 64 128 256 512; do
    MPKI=$(grep "Branch Prediction Accuracy" \
        $RESULTS_DIR/sets_${SETS}/server_001.txt 2>/dev/null | \
        awk '{print $8}')
    BASIC=$(grep "Basic BTB sets:" \
        $RESULTS_DIR/sets_${SETS}/server_001.txt 2>/dev/null | \
        awk '{print $4}')
    echo "sets_${SETS}: BTB_sets_used=$BASIC MPKI=$MPKI"
done
