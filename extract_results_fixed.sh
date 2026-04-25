#!/bin/bash

RESULTS_DIR=~/convbtb_results
OUTPUT_FILE=~/convbtb_summary.csv
SET_SIZES=(64 128 256 512 1024 2048 4096)

echo "set_size,trace,ipc,mpki,accuracy" > $OUTPUT_FILE

ERRORS=0
SUCCESS=0

for SETS in "${SET_SIZES[@]}"; do
    echo "Extracting set_size=$SETS ..."
    
    for RESULT_FILE in $RESULTS_DIR/sets_${SETS}/*.txt; do
        [ -f "$RESULT_FILE" ] || continue
        TRACE=$(basename "$RESULT_FILE" .txt)
        
        # IPC is the LAST word on the "Finished CPU 0" line
        # Line: "Finished CPU 0 instructions: 50000000 cycles: 52292064 cumulative IPC: 0.956168"
        # Field positions: 1=Finished 2=CPU 3=0 4=instructions: 5=50000000 6=cycles: 7=52292064 8=cumulative 9=IPC: 10=0.956168
        IPC=$(grep "^Finished CPU 0" "$RESULT_FILE" | awk '{print $10}')
        
        # MPKI line: "CPU 0 Branch Prediction Accuracy: 96.3135% MPKI: 6.28646"
        # Field positions: 1=CPU 2=0 3=Branch 4=Prediction 5=Accuracy: 6=96.3135% 7=MPKI: 8=6.28646
        MPKI=$(grep "Branch Prediction Accuracy" "$RESULT_FILE" | awk '{print $8}')
        
        # Accuracy: field 6 = "96.3135%" → remove the %
        ACCURACY=$(grep "Branch Prediction Accuracy" "$RESULT_FILE" | \
                   awk '{print $6}' | tr -d '%')
        
        if [ -n "$IPC" ] && [ -n "$MPKI" ] && [ -n "$ACCURACY" ]; then
            echo "$SETS,$TRACE,$IPC,$MPKI,$ACCURACY" >> $OUTPUT_FILE
            SUCCESS=$((SUCCESS + 1))
        else
            echo "  WARNING: Missing data for sets=$SETS trace=$TRACE"
            echo "    IPC='$IPC' MPKI='$MPKI' ACC='$ACCURACY'"
            ERRORS=$((ERRORS + 1))
        fi
    done
done

echo ""
echo "=== Extraction Complete ==="
echo "Successful: $SUCCESS rows"
echo "Errors: $ERRORS rows"
echo "Total rows in CSV (including header): $(wc -l < $OUTPUT_FILE)"
echo ""
echo "=== First 15 rows ==="
head -15 $OUTPUT_FILE
