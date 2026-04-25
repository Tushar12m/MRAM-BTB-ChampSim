#!/bin/bash

RESULTS_DIR=~/mram_results
OUTPUT_FILE=~/mram_summary.csv
SET_SIZES=(512 1024 2048 4096)
# ONLY these 4 — no 64, 128, 256

echo "set_size,trace,ipc,mpki,accuracy" > $OUTPUT_FILE
SUCCESS=0
ERRORS=0

for SETS in "${SET_SIZES[@]}"; do
    # Double check this folder actually exists
    if [ ! -d "$RESULTS_DIR/sets_${SETS}" ]; then
        echo "WARNING: $RESULTS_DIR/sets_${SETS} does not exist, skipping"
        continue
    fi
    echo "Extracting set_size=$SETS ..."

    for RESULT_FILE in $RESULTS_DIR/sets_${SETS}/*.txt; do
        [ -f "$RESULT_FILE" ] || continue
        TRACE=$(basename "$RESULT_FILE" .txt)

        IPC=$(grep "^Finished CPU 0" "$RESULT_FILE" | awk '{print $10}')
        MPKI=$(grep "Branch Prediction Accuracy" "$RESULT_FILE" | awk '{print $8}')
        ACCURACY=$(grep "Branch Prediction Accuracy" "$RESULT_FILE" | \
                   awk '{print $6}' | tr -d '%')

        if [ -n "$IPC" ] && [ -n "$MPKI" ] && [ -n "$ACCURACY" ]; then
            echo "$SETS,$TRACE,$IPC,$MPKI,$ACCURACY" >> $OUTPUT_FILE
            SUCCESS=$((SUCCESS+1))
        else
            echo "  WARNING: Missing data sets=$SETS trace=$TRACE"
            ERRORS=$((ERRORS+1))
        fi
    done
done

echo ""
echo "Done! Success=$SUCCESS Errors=$ERRORS"
echo "Expected: 140 rows (4 × 35)"
echo "CSV rows: $(wc -l < $OUTPUT_FILE) (including header)"
echo ""
echo "=== First 8 rows ==="
head -8 $OUTPUT_FILE

echo ""
echo "=== Verify set sizes in CSV (should only be 512,1024,2048,4096) ==="
awk -F',' 'NR>1 {print $1}' $OUTPUT_FILE | sort -u
