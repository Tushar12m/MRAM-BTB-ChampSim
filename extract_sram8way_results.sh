#!/bin/bash

RESULTS_DIR=~/sram8way_results
OUTPUT_FILE=~/sram8way_summary.csv
SET_SIZES=(64 128 256 512 1024 2048 4096)

echo "set_size,trace,ipc,mpki,accuracy" > $OUTPUT_FILE

SUCCESS=0
ERRORS=0

for SETS in "${SET_SIZES[@]}"; do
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
            SUCCESS=$((SUCCESS + 1))
        else
            echo "  WARNING: Missing data sets=$SETS trace=$TRACE"
            ERRORS=$((ERRORS + 1))
        fi
    done
done

echo ""
echo "Done! Success=$SUCCESS Errors=$ERRORS"
echo "Expected: 245 rows"
echo "Total rows: $(wc -l < $OUTPUT_FILE) (including header)"
head -5 $OUTPUT_FILE
