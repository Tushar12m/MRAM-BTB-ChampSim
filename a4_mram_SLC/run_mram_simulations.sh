#!/bin/bash

# ============================================================
# Run MRAM BTB simulations: 7 set sizes × 35 server traces
# Total: 245 simulations, parallel batches of 4
# ============================================================

CHAMPSIM_DIR=~/ChampSim-master-BTBX
TRACE_DIR=$CHAMPSIM_DIR/dpc3_traces/ipc1_public
# Location of all 35 server trace files

RESULTS_DIR=~/mram_results
# Where to save simulation output files
# Structure: ~/mram_results/sets_64/server_001.txt etc.

MAX_PARALLEL=4
# Run 4 simulations simultaneously
# Each uses ~1-2GB RAM and 1 CPU core
# 4 parallel = good balance of speed vs resource usage

SET_SIZES=(512 1024 2048 4096)
WARMUP=10000000
# 50 million warmup instructions
# Fills the BTB with realistic data before measuring
# Without warmup, BTB starts empty — not representative

SIMULATION=50000000
# 50 million simulation instructions
# This is the window we measure IPC/MPKI/Accuracy in

mkdir -p $RESULTS_DIR

# Get list of all server traces
TRACES=($(ls $TRACE_DIR | grep "^server_"))
echo "Found ${#TRACES[@]} server traces"
echo "Running MRAM simulations..."
echo ""

for SETS in "${SET_SIZES[@]}"; do
    echo "=== Set size: $SETS ==="
    mkdir -p $RESULTS_DIR/sets_${SETS}
    # Create output directory for this set size

    JOBS=0
    # Job counter — tracks how many background processes are running

    for TRACE in "${TRACES[@]}"; do
        TRACE_BASE="${TRACE%.champsimtrace.xz}"
        # Strip extension to get clean trace name e.g. server_001

        RESULT_FILE=$RESULTS_DIR/sets_${SETS}/${TRACE_BASE}.txt
        # Output file: ~/mram_results/sets_512/server_001.txt

        # Skip if already done (allows resuming interrupted runs)
        if [ -f "$RESULT_FILE" ] && [ -s "$RESULT_FILE" ]; then
            continue
            # -f = is a regular file
            # -s = has non-zero size
            # Both must be true to skip
        fi

        # Run simulation in BACKGROUND with &
        $CHAMPSIM_DIR/bin/champsim_mram_${SETS}sets \
            -warmup_instructions $WARMUP \
            -simulation_instructions $SIMULATION \
            -traces $TRACE_DIR/$TRACE \
            > $RESULT_FILE 2>&1 &
        # & = run in background, don't wait for it
        # > $RESULT_FILE = save all output to file
        # 2>&1 = also save stderr to same file

        JOBS=$((JOBS + 1))

        if [ $JOBS -ge $MAX_PARALLEL ]; then
            wait
            # BLOCK until all background jobs finish
            JOBS=0
            # Reset counter for next batch
        fi
    done

    wait
    # Wait for any remaining jobs in the last batch

    COUNT=$(ls $RESULTS_DIR/sets_${SETS}/ | wc -l)
    echo "  Completed: $COUNT / ${#TRACES[@]} traces"
done

echo ""
echo "=== All MRAM simulations complete ==="
echo "Results in: $RESULTS_DIR"
