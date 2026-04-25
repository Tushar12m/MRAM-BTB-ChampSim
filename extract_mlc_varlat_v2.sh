#!/bin/bash
RESULTS_DIR=~/mlc_varlat_results
OUTPUT_FILE=~/mlc_varlat_v2_summary.csv   # NEW name — different from old run
SET_SIZES=(512 1024 2048 4096)
EXPECTED_SOFT=(3 4 5 6)
EXPECTED_HARD=(7 9 11 13)

echo "set_size,trace,ipc,mpki,accuracy,soft_latency,hard_latency,soft_verify,hard_verify,overall_verify" \
    > $OUTPUT_FILE

SUCCESS=0; ERRORS=0; WRONG=0

for idx in "${!SET_SIZES[@]}"; do
    SETS=${SET_SIZES[$idx]}
    EXP_S=${EXPECTED_SOFT[$idx]}
    EXP_H=${EXPECTED_HARD[$idx]}
    echo "Extracting sets=$SETS (soft=+$EXP_S hard=+$EXP_H)..."

    for FILE in $RESULTS_DIR/sets_${SETS}/*.txt; do
        [ -f "$FILE" ] || continue
        TRACE=$(basename "$FILE" .txt)

        IPC=$(grep "^Finished CPU 0" "$FILE" | awk '{print $10}')
        MPKI=$(grep "Branch Prediction Accuracy" "$FILE" | awk '{print $8}')
        ACC=$(grep "Branch Prediction Accuracy" "$FILE" | \
              awk '{print $6}' | tr -d '%')

        # Use "Soft latency:" with colon to match ONLY the config line
        # NOT "Soft latency:" which could appear in the report section
        SOFT_LAT=$(grep "\[MLC-VAR\] Soft latency:" "$FILE" | \
                   head -1 | awk '{print $4}' | tr -d '+')
        HARD_LAT=$(grep "\[MLC-VAR\] Hard latency:" "$FILE" | \
                   head -1 | awk '{print $4}' | tr -d '+')

        # Extract verification from report section
        SOFT_VER=$(grep "\[MLC-VAR\]   Soft verify:" "$FILE" | awk '{print $3}')
        HARD_VER=$(grep "\[MLC-VAR\]   Hard verify:" "$FILE" | awk '{print $3}')
        OVERALL=$(grep "\[MLC-VAR\] OVERALL:" "$FILE" | awk '{print $3}')

        # Flag wrong latencies
        if [ -n "$SOFT_LAT" ] && [ "$SOFT_LAT" != "$EXP_S" ]; then
            echo "  ✗ SOFT WRONG: sets=$SETS trace=$TRACE got=$SOFT_LAT expected=$EXP_S"
            WRONG=$((WRONG+1))
        fi
        if [ -n "$HARD_LAT" ] && [ "$HARD_LAT" != "$EXP_H" ]; then
            echo "  ✗ HARD WRONG: sets=$SETS trace=$TRACE got=$HARD_LAT expected=$EXP_H"
            WRONG=$((WRONG+1))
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
echo "Done! Success=$SUCCESS Errors=$ERRORS WrongLatency=$WRONG"
echo "Expected: 140 rows (4 × 35)"
echo "CSV rows: $(wc -l < $OUTPUT_FILE) (including header)"
echo ""
echo "=== First 4 rows ==="
head -4 $OUTPUT_FILE
echo ""
echo "=== Latency check (must match expected) ==="
awk -F',' 'NR>1 {print $1, "soft="$6, "hard="$7}' $OUTPUT_FILE | sort -uk1,1
echo ""
echo "=== Verification results ==="
awk -F',' 'NR>1 {print $10}' $OUTPUT_FILE | sort | uniq -c
