#!/bin/bash

CHAMPSIM_DIR=~/ChampSim-master-BTBX
TRACE_DIR=$CHAMPSIM_DIR/dpc3_traces/ipc1_public
RESULTS_DIR=~/mram_varlat_results
SET_SIZES=(512 1024 2048 4096)
EXPECTED_LATENCIES=(3 4 5 6)

mkdir -p $RESULTS_DIR
TRACES=($(ls $TRACE_DIR | grep "^server_"))
echo "Found ${#TRACES[@]} server traces"
echo "Running MRAM Variable Latency simulations..."
echo ""

for idx in "${!SET_SIZES[@]}"; do
    SETS=${SET_SIZES[$idx]}
    EXPECTED_LAT=${EXPECTED_LATENCIES[$idx]}

    echo "=== $SETS sets (write latency = +$EXPECTED_LAT cycles) ==="
    mkdir -p $RESULTS_DIR/sets_${SETS}
    JOBS=0

    for TRACE in "${TRACES[@]}"; do
        TRACE_BASE="${TRACE%.champsimtrace.xz}"
        RESULT_FILE=$RESULTS_DIR/sets_${SETS}/${TRACE_BASE}.txt

        # Skip if complete (resume support)
        if [ -f "$RESULT_FILE" ] && \
           grep -q "Branch Prediction Accuracy" "$RESULT_FILE" 2>/dev/null; then
            continue
        fi
        rm -f "$RESULT_FILE"

        # Run in background
        # 50M warmup + 50M simulation (same as all other experiments)
        # The binary auto-sets latency based on set size at runtime
        $CHAMPSIM_DIR/bin/champsim_mram_varlat_${SETS}sets \
            -warmup_instructions 50000000 \
            -simulation_instructions 50000000 \
            -traces $TRACE_DIR/$TRACE \
            > $RESULT_FILE 2>&1 &

        JOBS=$((JOBS+1))
        if [ $JOBS -ge 4 ]; then wait; JOBS=0; fi
    done
    wait

    COUNT=$(ls $RESULTS_DIR/sets_${SETS}/ | wc -l)
    echo "  Completed: $COUNT/35 traces"

    # Immediate verification: check first result file
    FIRST_RESULT=$RESULTS_DIR/sets_${SETS}/server_001.txt
    if [ -f "$FIRST_RESULT" ]; then
        echo "  Verification (server_001):"
        grep "\[MRAM-VAR\]" "$FIRST_RESULT" | head -6
        # CORRECTED: Extracts field 4 instead of NF
        ACTUAL_LAT=$(grep "\[MRAM-VAR\] Write latency" "$FIRST_RESULT" | awk '{print $4}' | head -1)
        if [ "$ACTUAL_LAT" = "$EXPECTED_LAT" ]; then
            echo "  ✓ Latency verified: $ACTUAL_LAT cycles (expected $EXPECTED_LAT)"
        else
            echo "  ✗ Latency MISMATCH: got $ACTUAL_LAT, expected $EXPECTED_LAT"
        fi
    fi
    echo ""
done

echo "=== All MRAM Variable Latency simulations complete ==="
echo ""
echo "=== Summary verification ==="
echo "MPKI should decrease as sets increase"
echo "Write latency should increase as sets increase"
for idx in "${!SET_SIZES[@]}"; do
    SETS=${SET_SIZES[$idx]}
    EXPECTED_LAT=${EXPECTED_LATENCIES[$idx]}
    FILE=$RESULTS_DIR/sets_${SETS}/server_001.txt
    IPC=$(grep "^Finished CPU 0" "$FILE" 2>/dev/null | awk '{print $10}')
    MPKI=$(grep "Branch Prediction Accuracy" "$FILE" 2>/dev/null | awk '{print $8}')
    # CORRECTED: Extracts field 4 for latency and field 3 for verification
    LAT=$(grep "\[MRAM-VAR\] Write latency" "$FILE" 2>/dev/null | awk '{print $4}' | head -1)
    VERIFY=$(grep "\[MRAM-VAR\] Verification" "$FILE" 2>/dev/null | awk '{print $3}' | head -1)
    echo "  sets=$SETS: IPC=$IPC MPKI=$MPKI latency=$LAT (expected $EXPECTED_LAT) verify=$VERIFY"
done
