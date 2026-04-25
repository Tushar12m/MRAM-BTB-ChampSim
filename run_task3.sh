#!/bin/bash

# ============================================================
# Task 3: Per-set conflict counting
# Set sizes: 512 and 1024
# Trace: server_001
# ============================================================

CHAMPSIM_DIR=~/ChampSim-master-BTBX
# The root directory of your ChampSim installation
# All binaries, source files, and traces live under here

TRACE=$CHAMPSIM_DIR/dpc3_traces/ipc1_public/server_001.champsimtrace.xz
# The single trace file we run for both experiments
# server_001 is a representative server workload from the SPEC CPU suite

RESULTS_DIR=~/task3_results
# Where we save the raw simulation output files
# Each file will contain thousands of [PERSETCONFLICT] lines

SET_SIZES=(512 1024)
# Only two set sizes for Task 3
# 512 → 512 individual conflict counts in the CSV
# 1024 → 1024 individual conflict counts in the CSV

mkdir -p $RESULTS_DIR
# -p means: create the directory AND any missing parent directories
# No error if the directory already exists

echo "========================================"
echo "Task 3: Per-Set Conflict Analysis"
echo "========================================"
echo ""

cd $CHAMPSIM_DIR
# We must cd into the ChampSim directory because build_champsim.sh
# uses relative paths like btb/convBTB.btb and branch/*.bpred
# Running it from elsewhere would cause "file not found" errors

for SETS in "${SET_SIZES[@]}"; do
# ${SET_SIZES[@]} expands to: 512 1024
# The loop runs twice: once with SETS=512, once with SETS=1024

    echo "----------------------------------------"
    echo "Processing $SETS sets..."
    echo "----------------------------------------"

    # STEP A: Copy the per-set-conflict instrumented file as the active BTB
    cp btb/convBTB_persetconflict.btb btb/convBTB.btb
    # build_champsim.sh always reads from btb/convBTB.btb
    # So we copy our modified file there before building
    # convBTB_persetconflict.btb has all our tracking code
    # convBTB.btb is overwritten — that is intentional

    # STEP B: Inject the target set size using sed
    sed -i "s/btb_partition\[0\]\.init_btb([0-9]\+, 7)/btb_partition[0].init_btb($SETS, 7)/" \
        btb/convBTB.btb
    # sed -i = edit file in place (modify the actual file)
    # s/FIND/REPLACE/ = substitution command
    # btb_partition\[0\] = literal text btb_partition[0]
    #   (brackets need \ because [ and ] are special regex characters)
    # \. = literal dot (. means "any character" in regex, \ escapes it)
    # [0-9]\+ = one or more digit characters (matches any number: 64,256,512,etc)
    # $SETS = bash replaces this with 512 or 1024

    # Verify the sed worked correctly
    echo "Partition config after sed:"
    grep "init_btb" btb/convBTB.btb | grep -v "//"
    # grep -v "//" excludes commented-out lines
    # You should see:
    #   btb_partition[0].init_btb(512, 7);   ← changes each iteration
    #   btb_partition[1].init_btb(64, 1);    ← always stays 64

    # STEP C: Force complete rebuild from scratch
    make clean > /dev/null 2>&1
    # make clean deletes all compiled object files (.o files)
    # Without this, make might skip recompiling btb.cc if timestamps
    # look the same — giving you a binary with the WRONG set size
    # > /dev/null discards stdout (we don't want to see clean output)
    # 2>&1 redirects stderr to the same place as stdout (also discarded)

    # STEP D: Build using ChampSim's build script
    echo "Building..."
    ./build_champsim.sh hashed_perceptron convBTB \
        no next_line spp_dev no lru 1 2>&1 | tail -5
    # Arguments:
    #   hashed_perceptron = branch direction predictor (bpred)
    #   convBTB           = BTB design (reads btb/convBTB.btb)
    #   no                = L1I prefetcher (none)
    #   next_line         = L1D prefetcher
    #   spp_dev           = L2C prefetcher
    #   no                = LLC prefetcher (none)
    #   lru               = LLC replacement policy
    #   1                 = number of cores
    # 2>&1 | tail -5: show only last 5 lines of build output
    # This lets us see success/failure without pages of compiler output

    # STEP E: Verify binary was created and rename it
    BINARY_SRC="bin/hashed_perceptron-convBTB-no-next_line-spp_dev-no-lru-1core"
    BINARY_DST="bin/champsim_task3_${SETS}sets"

    if [ ! -f "$BINARY_SRC" ]; then
        # -f tests if a regular file exists at that path
        echo "✗ BUILD FAILED for $SETS sets — binary not found"
        echo "  Showing compile errors:"
        make 2>&1 | grep "error:" | head -10
        continue
        # continue = skip to next loop iteration (try next set size)
    fi

    mv $BINARY_SRC $BINARY_DST
    # mv = move/rename the file
    # We rename so the filename tells us exactly what configuration it contains
    echo "✓ Built: $BINARY_DST"

    # STEP F: Run the simulation
    RESULT_FILE=$RESULTS_DIR/persetconflict_${SETS}sets.txt
    # Output file path: e.g. ~/task3_results/persetconflict_512sets.txt
    # This file will contain ALL simulation output including [PERSETCONFLICT] lines

    echo "Running simulation on server_001..."
    $BINARY_DST \
        -warmup_instructions 50000000 \
        -simulation_instructions 50000000 \
        -traces $TRACE \
        > $RESULT_FILE 2>&1
    # -warmup_instructions 50000000 = run 50M instructions to warm up caches
    #   Warmup fills the BTB with realistic data before we measure
    #   Without warmup, the BTB starts empty — not representative of real workloads
    # -simulation_instructions 50000000 = then measure the next 50M instructions
    #   This is the region we actually count conflicts in
    # -traces $TRACE = path to the compressed trace file
    # > $RESULT_FILE = redirect all stdout to the result file
    # 2>&1 = also redirect stderr to the same file
    # Note: NO & at the end — we run SEQUENTIALLY (not parallel)
    # Because each run takes ~6 min and we only have 2 — no need for parallelism

    echo "Simulation complete!"

    # STEP G: Quick preview of results
    echo "Per-set conflict preview (first 5 sets of partition 0):"
    grep "\[PERSETCONFLICT\] partition=0 set=" $RESULT_FILE | head -5
    # grep "\[PERSETCONFLICT\]" filters to only lines with our tag
    # \ before [ and ] because grep treats them as special characters
    # head -5 shows first 5 matching lines

    echo "Summary line:"
    grep "\[PERSETCONFLICT\] partition=0 numSets=" $RESULT_FILE
    echo ""
done

# STEP H: Restore original clean convBTB.btb
cp btb/convBTB.btb.clean_backup btb/convBTB.btb
echo "✓ Restored original convBTB.btb"

echo ""
echo "========================================"
echo "Task 3 simulations complete!"
echo "Results in: $RESULTS_DIR"
echo "========================================"

# Show what files were created
ls -lh $RESULTS_DIR/
