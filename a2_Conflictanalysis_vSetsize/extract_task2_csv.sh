#!/bin/bash

RESULTS_DIR=~/conflict_results
OUTPUT_CSV=~/task2_summary.csv

# Create the CSV Header
echo "set_size,total_evictions,avg_per_set,max_in_hot_set,mpki" > $OUTPUT_CSV

SET_SIZES=(64 128 256 512 1024 2048 4096)

echo "Extracting Task 2 Data to CSV..."

for SETS in "${SET_SIZES[@]}"; do
    FILE=$RESULTS_DIR/conflicts_${SETS}sets.txt
    
    if [ -f "$FILE" ]; then
        # Grab the line for Partition 0 (The Main BTB)
        PART0_LINE=$(grep "\[CONFLICT\] Partition=0" "$FILE")
        
        # Use 'grep -o' to pull out exactly the numbers we need
        TOTAL=$(echo "$PART0_LINE" | grep -o 'total=[0-9]*' | cut -d'=' -f2)
        AVG=$(echo "$PART0_LINE" | grep -o 'avg_per_set=[0-9.]*' | cut -d'=' -f2)
        MAX=$(echo "$PART0_LINE" | grep -o 'max=[0-9]* ' | cut -d'=' -f2 | tr -d ' ')
        
        # Grab the MPKI just to have it side-by-side
        MPKI=$(grep "Branch Prediction Accuracy" "$FILE" | awk '{print $8}')
        
        # Save to CSV
        echo "$SETS,$TOTAL,$AVG,$MAX,$MPKI" >> $OUTPUT_CSV
    else
        echo "Missing data for $SETS sets!"
    fi
done

echo "Done! Data saved to $OUTPUT_CSV"
cat $OUTPUT_CSV
