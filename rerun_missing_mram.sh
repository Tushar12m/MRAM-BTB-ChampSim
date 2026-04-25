#!/bin/bash

CHAMPSIM_DIR=~/ChampSim-master-BTBX
TRACE_DIR=$CHAMPSIM_DIR/dpc3_traces/ipc1_public
RESULTS_DIR=~/mram_results

# Only re-run sets_512 since that's where files are missing
SETS=128
mkdir -p $RESULTS_DIR/sets_${SETS}

echo "Re-running missing simulations for sets_${SETS}..."

TRACES=($(ls $TRACE_DIR | grep "^server_"))
JOBS=0

for TRACE in "${TRACES[@]}"; do
    TRACE_BASE="${TRACE%.champsimtrace.xz}"
    RESULT_FILE=$RESULTS_DIR/sets_${SETS}/${TRACE_BASE}.txt

    # Check if file exists AND has the key output line
    # A file might exist but be empty/incomplete if Ctrl+C interrupted it
    if [ -f "$RESULT_FILE" ] && \
       grep -q "Branch Prediction Accuracy" "$RESULT_FILE" 2>/dev/null; then
        echo "  OK (already complete): $TRACE_BASE"
        continue
    fi

    # File missing or incomplete — delete and rerun
    rm -f "$RESULT_FILE"
    echo "  Running: $TRACE_BASE"

    $CHAMPSIM_DIR/bin/champsim_mram_${SETS}sets \
        -warmup_instructions 50000000 \
        -simulation_instructions 50000000 \
        -traces $TRACE_DIR/$TRACE \
        > $RESULT_FILE 2>&1 &

    JOBS=$((JOBS + 1))
    if [ $JOBS -ge 4 ]; then
        wait
        JOBS=0
    fi
done

wait
echo ""
echo "Done! Checking results for sets_${SETS}:"
COUNT=$(ls $RESULTS_DIR/sets_${SETS}/ | wc -l)
echo "  Files: $COUNT / ${#TRACES[@]}"

# Verify all have Branch Prediction line
COMPLETE=0
for TRACE in "${TRACES[@]}"; do
    TRACE_BASE="${TRACE%.champsimtrace.xz}"
    RESULT_FILE=$RESULTS_DIR/sets_${SETS}/${TRACE_BASE}.txt
    if grep -q "Branch Prediction Accuracy" "$RESULT_FILE" 2>/dev/null; then
        COMPLETE=$((COMPLETE + 1))
    fi
done
echo "  Complete (have results): $COMPLETE / ${#TRACES[@]}"
