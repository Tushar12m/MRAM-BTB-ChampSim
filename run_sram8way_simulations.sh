#!/bin/bash

CHAMPSIM_DIR=~/ChampSim-master-BTBX
TRACE_DIR=$CHAMPSIM_DIR/dpc3_traces/ipc1_public
RESULTS_DIR=~/sram8way_results
# New results directory — separate from Task 1 (7-way) results
# This keeps Task 1 data intact for comparison

MAX_PARALLEL=4
SET_SIZES=(64 128 256 512 1024 2048 4096)
WARMUP=50000000
SIMULATION=50000000

mkdir -p $RESULTS_DIR
TRACES=($(ls $TRACE_DIR | grep "^server_"))
echo "Found ${#TRACES[@]} server traces"
echo "Running SRAM 8-way simulations..."
echo ""

for SETS in "${SET_SIZES[@]}"; do
    echo "=== Set size: $SETS ==="
    mkdir -p $RESULTS_DIR/sets_${SETS}

    JOBS=0
    for TRACE in "${TRACES[@]}"; do
        TRACE_BASE="${TRACE%.champsimtrace.xz}"
        RESULT_FILE=$RESULTS_DIR/sets_${SETS}/${TRACE_BASE}.txt

        # Skip if complete
        if [ -f "$RESULT_FILE" ] && \
           grep -q "Branch Prediction Accuracy" "$RESULT_FILE" 2>/dev/null; then
            continue
        fi

        rm -f "$RESULT_FILE"

        $CHAMPSIM_DIR/bin/champsim_sram8way_${SETS}sets \
            -warmup_instructions $WARMUP \
            -simulation_instructions $SIMULATION \
            -traces $TRACE_DIR/$TRACE \
            > $RESULT_FILE 2>&1 &

        JOBS=$((JOBS + 1))
        if [ $JOBS -ge $MAX_PARALLEL ]; then
            wait
            JOBS=0
        fi
    done
    wait

    COUNT=$(ls $RESULTS_DIR/sets_${SETS}/ | wc -l)
    echo "  Completed: $COUNT / ${#TRACES[@]} traces"
done

echo ""
echo "=== All SRAM 8-way simulations complete ==="
echo "Results in: $RESULTS_DIR"
