#!/bin/bash

RESULTS_DIR=~/sram_varlat_results
OUTPUT_FILE=~/sram_varlat_summary.csv
SET_SIZES=(512 1024 2048 4096)
EXPECTED_LATENCIES=(1 2 3 4)

echo "set_size,trace,ipc,mpki,accuracy,write_latency,penalty_correct" > $OUTPUT_FILE
SUCCESS=0
ERRORS=0

for idx in "${!SET_SIZES[@]}"; do
    SETS=${SET_SIZES[$idx]}
    EXPECTED_LAT=${EXPECTED_LATENCIES[$idx]}
    echo "Extracting set_size=$SETS (expected latency: $EXPECTED_LAT)..."

    for FILE in $RESULTS_DIR/sets_${SETS}/*.txt; do
        [ -f "$FILE" ] || continue
        TRACE=$(basename "$FILE" .txt)

        # Field 10: "Finished CPU 0 instructions: X cycles: X cumulative IPC: Y"
        IPC=$(grep "^Finished CPU 0" "$FILE" | awk '{print $10}')

        # Field 8: "CPU 0 Branch Prediction Accuracy: X% MPKI: Y"
        MPKI=$(grep "Branch Prediction Accuracy" "$FILE" | awk '{print $8}')

        # Field 6, strip %
        ACC=$(grep "Branch Prediction Accuracy" "$FILE" | \
              awk '{print $6}' | tr -d '%')

        # TWO lines match "[SRAM-VAR] Write latency" in result file:
        # Line 1 (early print): "[SRAM-VAR] Write latency:   1 cycles"
        # Line 2 (in report):   "[SRAM-VAR] Write latency this run:  1 cycles"
        # We want ONLY the first line → head -1
        # On that line: $1=[SRAM-VAR] $2=Write $3=latency: $4=NUMBER $5=cycles
        LATENCY=$(grep "\[SRAM-VAR\] Write latency:" "$FILE" | \
                  head -1 | awk '{print $4}')
        # NOTE: grep for "latency:" with colon — matches ONLY the first line
        # "Write latency:   1 cycles" has colon after latency
        # "Write latency this run:  1 cycles" has colon after "run"
        # So grep "latency:" only matches the first line

        # Penalty verification
        PENALTY=$(grep "\[SRAM-VAR\] Total penalty cycles" "$FILE" | \
                  awk '{print $NF}')
        EXPECTED_PENALTY=$(grep "\[SRAM-VAR\] Expected penalty" "$FILE" | \
                           awk '{print $NF}')

        if [ -n "$PENALTY" ] && [ -n "$EXPECTED_PENALTY" ] && \
           [ "$PENALTY" = "$EXPECTED_PENALTY" ]; then
            CORRECT="YES"
        elif [ -z "$PENALTY" ]; then
            CORRECT="NO_REPORT"
        else
            CORRECT="NO"
        fi

        if [ -n "$IPC" ] && [ -n "$MPKI" ] && [ -n "$ACC" ]; then
            echo "$SETS,$TRACE,$IPC,$MPKI,$ACC,$LATENCY,$CORRECT" >> $OUTPUT_FILE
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
echo "=== First 6 rows ==="
head -6 $OUTPUT_FILE
echo ""
echo "=== Latency progression (must be 1,2,3,4) ==="
awk -F',' 'NR>1 {print $1, $6}' $OUTPUT_FILE | sort -uk1,1
echo ""
echo "=== Penalty check ==="
awk -F',' 'NR>1 {print $7}' $OUTPUT_FILE | sort | uniq -c
echo ""
echo "=== server_001 across set sizes ==="
for SETS in "${SET_SIZES[@]}"; do
    LINE=$(grep "^${SETS},server_001," $OUTPUT_FILE)
    IPC=$(echo "$LINE" | cut -d',' -f3)
    MPKI=$(echo "$LINE" | cut -d',' -f4)
    LAT=$(echo "$LINE" | cut -d',' -f6)
    echo "  sets=$SETS latency=+$LAT IPC=$IPC MPKI=$MPKI"
done
