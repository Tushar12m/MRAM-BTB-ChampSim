#!/bin/bash

RESULTS_DIR=~/mram_results
OUTPUT_FILE=~/mram_summary.csv
SET_SIZES=(512 1024 2048 4096)
# Only these 4 because that's what we built and ran

echo "set_size,trace,ipc,mpki,accuracy" > $OUTPUT_FILE

SUCCESS=0
ERRORS=0

for SETS in "${SET_SIZES[@]}"; do
    echo "Extracting set_size=$SETS ..."

    for RESULT_FILE in $RESULTS_DIR/sets_${SETS}/*.txt; do
        [ -f "$RESULT_FILE" ] || continue

        TRACE=$(basename "$RESULT_FILE" .txt)

        # Extract IPC — field 10 of "Finished CPU 0" line
        IPC=$(grep "^Finished CPU 0" "$RESULT_FILE" | awk '{print $10}')

        # Extract MPKI — field 8 of Branch Prediction line
        MPKI=$(grep "Branch Prediction Accuracy" "$RESULT_FILE" | awk '{print $8}')

        # Extract Accuracy — field 6, strip %
        ACCURACY=$(grep "Branch Prediction Accuracy" "$RESULT_FILE" | \
                   awk '{print $6}' | tr -d '%')

        if [ -n "$IPC" ] && [ -n "$MPKI" ] && [ -n "$ACCURACY" ]; then
            echo "$SETS,$TRACE,$IPC,$MPKI,$ACCURACY" >> $OUTPUT_FILE
            SUCCESS=$((SUCCESS + 1))
        else
            echo "  WARNING: Missing data for sets=$SETS trace=$TRACE"
            echo "    IPC='$IPC' MPKI='$MPKI' ACC='$ACCURACY'"
            # Show what the file actually contains for debugging
            echo "    File content check:"
            grep -c "Branch Prediction" "$RESULT_FILE" 2>/dev/null && \
                echo "    (Branch Prediction line exists)" || \
                echo "    (Branch Prediction line MISSING - file may be incomplete)"
            ERRORS=$((ERRORS + 1))
        fi
    done
done

echo ""
echo "Done! Success=$SUCCESS Errors=$ERRORS"
echo "Expected: $((4 * 35)) = 140 rows"
echo "Total rows in CSV: $(wc -l < $OUTPUT_FILE) (including header)"
echo ""
echo "First 5 rows:"
head -6 $OUTPUT_FILE
