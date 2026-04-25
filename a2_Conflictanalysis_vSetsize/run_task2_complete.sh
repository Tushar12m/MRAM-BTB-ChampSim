#!/bin/bash

# ============================================================
# TASK 2: Complete conflict experiment for all 7 set sizes
# ============================================================

CHAMPSIM_DIR=~/ChampSim-master-BTBX
TRACE=$CHAMPSIM_DIR/dpc3_traces/ipc1_public/server_001.champsimtrace.xz
RESULTS_DIR=~/conflict_results
SET_SIZES=(64 128 256 512 1024 2048 4096)

mkdir -p $RESULTS_DIR

echo "========================================"
echo "TASK 2: Conflict Analysis"
echo "Trace: server_001"
echo "Set sizes: ${SET_SIZES[@]}"
echo "========================================"
echo ""

cd $CHAMPSIM_DIR

# Save the conflict-instrumented file as base
if [ ! -f "btb/convBTB_conflict.btb" ]; then
    echo "ERROR: btb/convBTB_conflict.btb not found!"
    echo "Run the Python script in Step 2 first."
    exit 1
fi

for SETS in "${SET_SIZES[@]}"; do
    echo "========================================"
    echo "Processing $SETS sets..."
    echo "========================================"
    
    # Step A: Copy conflict-instrumented file as active BTB
    cp btb/convBTB_conflict.btb btb/convBTB.btb
    
    # Step B: Change partition 0 set size
    # Uses sed to replace whatever number is there with $SETS
    sed -i "s/btb_partition\[0\]\.init_btb([0-9]\+, 7)/btb_partition[0].init_btb($SETS, 7)/" \
        btb/convBTB.btb
    
    # Verify the sed worked
    echo "Partition 0 config:"
    grep "init_btb" btb/convBTB.btb | grep "partition\[0\]"
    
    # Step C: Build from scratch (make clean ensures correct code is used)
    echo "Building..."
    make clean > /dev/null 2>&1
    
    # Build using the same parameters as original experiments
    ./build_champsim.sh hashed_perceptron convBTB \
        no next_line spp_dev no lru 1 > /dev/null 2>&1
    
    # Check if binary was created
    BINARY="bin/hashed_perceptron-convBTB-no-next_line-spp_dev-no-lru-1core"
    if [ ! -f "$BINARY" ]; then
        echo "✗ BUILD FAILED for $SETS sets!"
        # Show the error
        ./build_champsim.sh hashed_perceptron convBTB \
            no next_line spp_dev no lru 1 2>&1 | grep "error:" | head -5
        continue
    fi
    
    echo "✓ Built successfully"
    
    # Step D: Run simulation
    echo "Running simulation..."
    $BINARY \
        -warmup_instructions 50000000 \
        -simulation_instructions 50000000 \
        -traces $TRACE \
        > $RESULTS_DIR/conflicts_${SETS}sets.txt 2>&1
    
    # Step E: Show conflict results
    echo "Results for $SETS sets:"
    grep "\[CONFLICT\]" $RESULTS_DIR/conflicts_${SETS}sets.txt
    
    # Also show MPKI for this run as sanity check
    MPKI=$(grep "Branch Prediction Accuracy" \
        $RESULTS_DIR/conflicts_${SETS}sets.txt | awk '{print $8}')
    echo "MPKI: $MPKI"
    echo ""
done

# Restore original convBTB.btb
cp btb/convBTB.btb.clean_backup btb/convBTB.btb
echo "✓ Restored original convBTB.btb"
echo ""
echo "========================================"
echo "ALL TASK 2 EXPERIMENTS COMPLETE!"
echo "Results saved in: $RESULTS_DIR"
echo "========================================"

# Show summary
echo ""
echo "=== CONFLICT SUMMARY ==="
for SETS in "${SET_SIZES[@]}"; do
    GRAND=$(grep "GRAND_TOTAL" $RESULTS_DIR/conflicts_${SETS}sets.txt | \
            grep -oP 'GRAND_TOTAL=\K[0-9]+')
    AVG=$(grep "Partition=0" $RESULTS_DIR/conflicts_${SETS}sets.txt | \
          grep -oP 'avg_per_set=\K[0-9.]+')
    MAX=$(grep "Partition=0" $RESULTS_DIR/conflicts_${SETS}sets.txt | \
          grep -oP ' max=\K[0-9]+' | head -1)
    echo "Sets=$SETS: Total=$GRAND Avg/Set=$AVG Max/Set=$MAX"
done
