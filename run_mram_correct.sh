#!/bin/bash

# ============================================================
# Run MRAM simulations: 4 set sizes × 35 server traces = 140
# Set sizes: 512, 1024, 2048, 4096 (professor's specification)
# Parallel: 4 at a time
# ============================================================

CHAMPSIM_DIR=~/ChampSim-master-BTBX
TRACE_DIR=$CHAMPSIM_DIR/dpc3_traces/ipc1_public
RESULTS_DIR=~/mram_results
# Separate directory from SRAM results
# Keeps experiments organized and independent

MAX_PARALLEL=4
# Run 4 simulations simultaneously
# Each uses ~1-2GB RAM + 1 CPU core
# 4 parallel = ~4x speedup without crashing system

SET_SIZES=(512 1024 2048 4096)
WARMUP=50000000
# 50 million WARMUP instructions
# Purpose: fill the BTB with realistic branch data
# Represents a server that has been running for a while
# The mram_total_penalty_cycles counter is RESET at end of warmup
# (by the finish_warmup() edit we made)
# So warmup write penalties do NOT count toward the final penalty

SIMULATION=50000000
# 50 million SIMULATION instructions
# This is the measurement window
# IPC, MPKI, Accuracy computed over these 50M instructions
# MRAM write penalty accumulated HERE (after warmup reset)
# penalty is added to finish_sim_cycle → affects reported IPC

mkdir -p $RESULTS_DIR

TRACES=($(ls $TRACE_DIR | grep "^server_"))
# ls lists all files in trace directory
# grep "^server_" filters to only filenames starting with server_
# $(  ) captures the output as a string
# (   ) makes it a bash array
echo "Found ${#TRACES[@]} server traces"
# ${#TRACES[@]} = number of elements in the array

echo "Starting MRAM simulations (512-4096 sets)..."
echo ""

for SETS in "${SET_SIZES[@]}"; do
    echo "=== Set size: $SETS (8 ways, +3 cycle write latency) ==="
    mkdir -p $RESULTS_DIR/sets_${SETS}
    # Create output directory for this set size
    # -p: no error if already exists

    JOBS=0
    # Counter for currently running background jobs

    for TRACE in "${TRACES[@]}"; do
        TRACE_BASE="${TRACE%.champsimtrace.xz}"
        # Remove the .champsimtrace.xz suffix
        # % is bash suffix stripping: removes pattern from end
        # Result: server_001 (clean name for output filename)

        RESULT_FILE=$RESULTS_DIR/sets_${SETS}/${TRACE_BASE}.txt
        # e.g. ~/mram_results/sets_512/server_001.txt

        # Check if already complete (resume support)
        if [ -f "$RESULT_FILE" ] && \
           grep -q "Branch Prediction Accuracy" "$RESULT_FILE" 2>/dev/null; then
            # -f: is a regular file?
            # -q: quiet mode (just returns true/false)
            # If file exists AND has the Branch Prediction line,
            # the simulation completed successfully — skip it
            echo "  Skip (done): $TRACE_BASE"
            continue
        fi

        # Delete incomplete file if it exists
        rm -f "$RESULT_FILE"
        # Handles files created by interrupted simulations
        # Partial files would cause extraction to fail

        # Run simulation in background
        $CHAMPSIM_DIR/bin/champsim_mram_${SETS}sets \
            -warmup_instructions $WARMUP \
            -simulation_instructions $SIMULATION \
            -traces $TRACE_DIR/$TRACE \
            > $RESULT_FILE 2>&1 &
        # & = run in background (shell does not wait)
        # > redirects stdout to result file
        # 2>&1 also redirects stderr to same file
        # So ALL output (including [MRAM] lines) goes to the file

        echo "  Started: $TRACE_BASE"
        JOBS=$((JOBS + 1))

        if [ $JOBS -ge $MAX_PARALLEL ]; then
            wait
            # BLOCK until all background jobs finish
            # After 4 jobs, wait for them before launching more
            JOBS=0
            # Reset counter for next batch
        fi
    done

    wait
    # Wait for final batch of jobs

    COUNT=$(ls $RESULTS_DIR/sets_${SETS}/ | wc -l)
    echo "  Completed: $COUNT / ${#TRACES[@]} traces"
    echo ""
done

echo "=== All MRAM simulations complete ==="
echo "Results: $RESULTS_DIR"
ls $RESULTS_DIR/
