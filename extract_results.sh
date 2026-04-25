#!/bin/bash

RESULTS_DIR=~/convbtb_results
OUTPUT_FILE=~/convbtb_summary.csv
SET_SIZES=(64 128 256 512 1024 2048 4096)

# Create CSV with header
echo "set_size,trace,ipc,mpki,accuracy" > $OUTPUT_FILE

for SETS in "${SET_SIZES[@]}"; do
    echo "Extracting set_size=$SETS ..."
    
    for RESULT_FILE in $RESULTS_DIR/sets_${SETS}/*.txt; do
        [ -f "$RESULT_FILE" ] || continue
        
        TRACE=$(basename "$RESULT_FILE" .txt)
        
        # Extract IPC from "Finished CPU 0" line
        # Format: Finished CPU 0 instructions: 50000000 cycles: 52292064 cumulative IPC: 0.956168
        IPC=$(grep "Finished CPU 0" "$RESULT_FILE" | \
              awk '{print $9}')
        
        # Extract MPKI from Branch Prediction line
        # Format: CPU 0 Branch Prediction Accuracy: 96.3135% MPKI: 6.28646
        MPKI=$(grep "Branch Prediction Accuracy" "$RESULT_FILE" | \
               awk '{print $8}')
        
        # Extract Accuracy (remove the % sign)
        ACCURACY=$(grep "Branch Prediction Accuracy" "$RESULT_FILE" | \
                   awk '{print $5}' | tr -d '%')
        
        # Only write if all values found
        if [ -n "$IPC" ] && [ -n "$MPKI" ] && [ -n "$ACCURACY" ]; then
            echo "$SETS,$TRACE,$IPC,$MPKI,$ACCURACY" >> $OUTPUT_FILE
        else
            echo "  WARNING: Missing data for sets=$SETS trace=$TRACE"
            echo "  IPC='$IPC' MPKI='$MPKI' ACC='$ACCURACY'"
        fi
    done
done

echo ""
echo "=== Extraction Complete ==="
echo "Total rows (including header): $(wc -l < $OUTPUT_FILE)"
echo ""
echo "First 10 rows:"
head -10 $OUTPUT_FILE
