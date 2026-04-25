#!/bin/bash

RESULTS_DIR=~/mlc_varlat_results
OUTPUT_FILE=~/mlc_varlat_summary.csv
SET_SIZES=(512 1024 2048 4096)
EXPECTED_SOFT=(3 4 5 6)
EXPECTED_HARD=(7 9 11 13)

echo "set_size,trace,ipc,mpki,accuracy,soft_latency,hard_latency,soft_verify,hard_verify,overall_verify" \
    > $OUTPUT_FILE

SUCCESS=0; ERRORS=0; WRONG_LAT=0

for idx in "${!SET_SIZES[@]}"; do
    SETS=${SET_SIZES[$idx]}
    EXP_SOFT=${EXPECTED_SOFT[$idx]}
    EXP_HARD=${EXPECTED_HARD[$idx]}
    echo "Extracting sets=$SETS (expected soft=+$EXP_SOFT hard=+$EXP_HARD)..."

    for FILE in $RESULTS_DIR/sets_${SETS}/*.txt; do
        [ -f "$FILE" ] || continue
        TRACE=$(basename "$FILE" .txt)

        # Standard performance metrics
        IPC=$(grep "^Finished CPU 0" "$FILE" | awk '{print $10}')
        MPKI=$(grep "Branch Prediction Accuracy" "$FILE" | awk '{print $8}')
        ACC=$(grep "Branch Prediction Accuracy" "$FILE" | \
              awk '{print $6}' | tr -d '%')

        # MLC-specific metrics
        # grep "Soft latency:" — colon present → matches short config line only
        SOFT_LAT=$(grep "\[MLC-VAR\] Soft latency:" "$FILE" | \
                   head -1 | awk '{print $4}' | tr -d '+')
        HARD_LAT=$(grep "\[MLC-VAR\] Hard latency:" "$FILE" | \
                   head -1 | awk '{print $4}' | tr -d '+')

        # Verification results from report function
        SOFT_VER=$(grep "\[MLC-VAR\]   Verification:" "$FILE" | \
                   head -1 | awk '{print $3}')
        HARD_VER=$(grep "\[MLC-VAR\]   Verification:" "$FILE" | \
                   tail -1 | awk '{print $3}')
        OVERALL=$(grep "\[MLC-VAR\] Overall verification:" "$FILE" | \
                  awk '{print $4}')

        # Flag wrong latencies
        if [ -n "$SOFT_LAT" ] && [ "$SOFT_LAT" != "$EXP_SOFT" ]; then
            echo "  ✗ SOFT LAT WRONG: sets=$SETS trace=$TRACE got=$SOFT_LAT expected=$EXP_SOFT"
            WRONG_LAT=$((WRONG_LAT+1))
        fi
        if [ -n "$HARD_LAT" ] && [ "$HARD_LAT" != "$EXP_HARD" ]; then
            echo "  ✗ HARD LAT WRONG: sets=$SETS trace=$TRACE got=$HARD_LAT expected=$EXP_HARD"
            WRONG_LAT=$((WRONG_LAT+1))
        fi

        if [ -n "$IPC" ] && [ -n "$MPKI" ] && [ -n "$ACC" ]; then
            echo "$SETS,$TRACE,$IPC,$MPKI,$ACC,$SOFT_LAT,$HARD_LAT,$SOFT_VER,$HARD_VER,$OVERALL" \
                >> $OUTPUT_FILE
            SUCCESS=$((SUCCESS+1))
        else
            echo "  WARNING: Missing data sets=$SETS trace=$TRACE"
            ERRORS=$((ERRORS+1))
        fi
    done
done

echo ""
echo "Done! Success=$SUCCESS Errors=$ERRORS WrongLatency=$WRONG_LAT"
echo "Expected: 140 rows (4 × 35)"
echo "CSV rows: $(wc -l < $OUTPUT_FILE) (including header)"
echo ""
echo "=== First 4 rows ==="
head -4 $OUTPUT_FILE
echo ""
echo "=== Latency progression (must show correct soft+hard per set size) ==="
awk -F',' 'NR>1 {print $1, "soft="$6, "hard="$7}' $OUTPUT_FILE | sort -uk1,1
echo ""
echo "=== Verification results ==="
awk -F',' 'NR>1 {print $10}' $OUTPUT_FILE | sort | uniq -c
echo "(Should all show CORRECT)"
echo ""
echo "=== IPC and MPKI for server_001 ==="
for SETS in "${SET_SIZES[@]}"; do
    LINE=$(grep "^${SETS},server_001," $OUTPUT_FILE)
    IPC=$(echo "$LINE" | cut -d',' -f3)
    MPKI=$(echo "$LINE" | cut -d',' -f4)
    SOFT=$(echo "$LINE" | cut -d',' -f6)
    HARD=$(echo "$LINE" | cut -d',' -f7)
    echo "  sets=$SETS: IPC=$IPC MPKI=$MPKI soft=+$SOFT hard=+$HARD"
done
