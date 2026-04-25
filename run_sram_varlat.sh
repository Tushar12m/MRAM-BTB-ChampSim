#!/bin/bash

CHAMPSIM_DIR=~/ChampSim-master-BTBX
TRACE_DIR=$CHAMPSIM_DIR/dpc3_traces/ipc1_public
RESULTS_DIR=~/sram_varlat_results
SET_SIZES=(512 1024 2048 4096)
EXPECTED_LATENCIES=(1 2 3 4)

mkdir -p $RESULTS_DIR
TRACES=($(ls $TRACE_DIR | grep "^server_"))
echo "Found ${#TRACES[@]} server traces"
echo "Running SRAM Variable Latency simulations..."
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

        if [ -f "$RESULT_FILE" ] && \
           grep -q "Branch Prediction Accuracy" "$RESULT_FILE" 2>/dev/null; then
            continue
        fi
        rm -f "$RESULT_FILE"

        $CHAMPSIM_DIR/bin/champsim_sram_varlat_${SETS}sets \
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

    # Verification — correct field parsing
    FIRST=$RESULTS_DIR/sets_${SETS}/server_001.txt
    if [ -f "$FIRST" ]; then
        echo "  [SRAM-VAR] lines from server_001:"
        grep "\[SRAM-VAR\]" "$FIRST" | head -6

        # Line: "[SRAM-VAR] Write latency:   1 cycles"
        # $1=[SRAM-VAR] $2=Write $3=latency: $4=NUMBER $5=cycles
        ACTUAL_LAT=$(grep "\[SRAM-VAR\] Write latency" "$FIRST" | awk '{print $4}')

        if [ "$ACTUAL_LAT" = "$EXPECTED_LAT" ]; then
            echo "  ✓ Latency verified: $ACTUAL_LAT cycles (expected $EXPECTED_LAT)"
        else
            echo "  ✗ Latency MISMATCH: got '$ACTUAL_LAT', expected '$EXPECTED_LAT'"
        fi
    fi
    echo ""
done

echo "=== All SRAM Variable Latency simulations complete ==="
echo ""
echo "=== Summary verification ==="
echo "IPC should DECREASE as sets increase (more penalty)"
echo "MPKI should DECREASE as sets increase (more capacity)"
for idx in "${!SET_SIZES[@]}"; do
    SETS=${SET_SIZES[$idx]}
    EXPECTED_LAT=${EXPECTED_LATENCIES[$idx]}
    FILE=$RESULTS_DIR/sets_${SETS}/server_001.txt
    IPC=$(grep "^Finished CPU 0" "$FILE" 2>/dev/null | awk '{print $10}')
    MPKI=$(grep "Branch Prediction Accuracy" "$FILE" 2>/dev/null | awk '{print $8}')
    # Correct field: $4 not $NF
    LAT=$(grep "\[SRAM-VAR\] Write latency" "$FILE" 2>/dev/null | awk '{print $4}')
    PENALTY=$(grep "\[SRAM-VAR\] Total penalty cycles" "$FILE" 2>/dev/null | awk '{print $NF}')
    EXPECTED_PENALTY=$(grep "\[SRAM-VAR\] Expected penalty" "$FILE" 2>/dev/null | awk '{print $NF}')
    if [ "$PENALTY" = "$EXPECTED_PENALTY" ] && [ -n "$PENALTY" ]; then
        VERIFY="CORRECT"
    else
        VERIFY="CHECK_MANUALLY"
    fi
    echo "  sets=$SETS: IPC=$IPC MPKI=$MPKI latency=+$LAT (expected +$EXPECTED_LAT) penalty=$VERIFY"
done
