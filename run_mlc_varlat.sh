#!/bin/bash
CHAMPSIM_DIR=~/ChampSim-master-BTBX
TRACE_DIR=$CHAMPSIM_DIR/dpc3_traces/ipc1_public
RESULTS_DIR=~/mlc_varlat_results
SET_SIZES=(512 1024 2048 4096)
SOFT_LATENCIES=(3 4 5 6)
HARD_LATENCIES=(7 9 11 13)

# Delete old wrong results
rm -rf $RESULTS_DIR
mkdir -p $RESULTS_DIR

TRACES=($(ls $TRACE_DIR | grep "^server_"))
echo "Found ${#TRACES[@]} traces"
echo "Running MRAM MLC CSM Variable Latency simulations..."
echo ""

for idx in "${!SET_SIZES[@]}"; do
    SETS=${SET_SIZES[$idx]}
    SOFT=${SOFT_LATENCIES[$idx]}
    HARD=${HARD_LATENCIES[$idx]}

    echo "=== $SETS sets | soft=+$SOFT | hard=+$HARD | 16 ways ==="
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

        $CHAMPSIM_DIR/bin/champsim_mlc_varlat_${SETS}sets \
            -warmup_instructions 50000000 \
            -simulation_instructions 50000000 \
            -traces $TRACE_DIR/$TRACE \
            > $RESULT_FILE 2>&1 &

        JOBS=$((JOBS+1))
        if [ $JOBS -ge 4 ]; then wait; JOBS=0; fi
    done
    wait

    COUNT=$(ls $RESULTS_DIR/sets_${SETS}/ | wc -l)
    echo "  Completed: $COUNT/35"

    FIRST=$RESULTS_DIR/sets_${SETS}/server_001.txt
    echo "  === Verification for sets=$SETS ==="

    # Check all MLC-VAR lines appear
    MLC_LINES=$(grep -c "\[MLC-VAR\]" "$FIRST" 2>/dev/null)
    echo "  [MLC-VAR] lines in result: $MLC_LINES (should be 14+)"
    if [ "$MLC_LINES" -lt 14 ]; then
        echo "  WARNING: Report function may not have executed"
    fi

    # Check latencies using field 4 (the number before 'cycles')
    ACTUAL_SOFT=$(grep "\[MLC-VAR\] Soft latency:" "$FIRST" | \
                  head -1 | awk '{print $4}' | tr -d '+')
    ACTUAL_HARD=$(grep "\[MLC-VAR\] Hard latency:" "$FIRST" | \
                  head -1 | awk '{print $4}' | tr -d '+')

    [ "$ACTUAL_SOFT" = "$SOFT" ] && \
        echo "  ✓ Soft latency: $ACTUAL_SOFT (expected $SOFT)" || \
        echo "  ✗ Soft latency WRONG: got $ACTUAL_SOFT, expected $SOFT"
    [ "$ACTUAL_HARD" = "$HARD" ] && \
        echo "  ✓ Hard latency: $ACTUAL_HARD (expected $HARD)" || \
        echo "  ✗ Hard latency WRONG: got $ACTUAL_HARD, expected $HARD"

    # Check overall verification
    OVERALL=$(grep "\[MLC-VAR\] OVERALL" "$FIRST" | awk '{print $3}')
    echo "  Overall verify: $OVERALL"

    IPC=$(grep "^Finished CPU 0" "$FIRST" | awk '{print $10}')
    MPKI=$(grep "Branch Prediction Accuracy" "$FIRST" | awk '{print $8}')
    echo "  IPC=$IPC MPKI=$MPKI"
    echo ""
done

echo "=== All MLC simulations complete ==="
echo ""
echo "=== IPC comparison: SRAM > SLC > MLC must hold ==="
for SETS in "${SET_SIZES[@]}"; do
    MLC=$(grep "^Finished CPU 0" $RESULTS_DIR/sets_${SETS}/server_001.txt | awk '{print $10}')
    SLC=$(grep "^Finished CPU 0" ~/mram_varlat_results/sets_${SETS}/server_001.txt 2>/dev/null | awk '{print $10}')
    SRAM=$(grep "^Finished CPU 0" ~/sram_varlat_results/sets_${SETS}/server_001.txt 2>/dev/null | awk '{print $10}')
    echo "  sets=$SETS: SRAM=$SRAM  SLC=$SLC  MLC=$MLC"
done
