cat > ~/extract_results.sh << 'EOF'
#!/bin/bash

RESULTS_DIR=~/convbtb_results
OUTPUT_FILE=~/convbtb_summary.csv
SET_SIZES=(64 128 256 512 1024 2048 4096)

# CSV header
echo "set_size,trace,ipc,mpki,accuracy" > $OUTPUT_FILE

for SETS in "${SET_SIZES[@]}"; do
    echo "Extracting sets=$SETS ..."
    
    for RESULT_FILE in $RESULTS_DIR/sets_${SETS}/*.txt; do
        [ -f "$RESULT_FILE" ] || continue
        
        TRACE=$(basename $RESULT_FILE .txt)
        
        # Extract IPC - last line with "cumulative IPC"
        IPC=$(grep "cumulative IPC" "$RESULT_FILE" | tail -1 | \
              awk '{for(i=1;i<=NF;i++) if($i=="IPC:") print $(i+1)}')
        
        # Extract MPKI
        MPKI=$(grep "MPKI:" "$RESULT_FILE" | head -1 | \
               awk '{for(i=1;i<=NF;i++) if($i=="MPKI:") print $(i+1)}')
        
        # Extract Accuracy - remove % sign
        ACCURACY=$(grep "Branch Prediction Accuracy:" "$RESULT_FILE" | \
                   awk '{for(i=1;i<=NF;i++) if($i=="Accuracy:") print $(i+1)}' | \
                   tr -d '%')
        
        echo "$SETS,$TRACE,$IPC,$MPKI,$ACCURACY" >> $OUTPUT_FILE
        echo "  $TRACE: IPC=$IPC MPKI=$MPKI ACC=$ACCURACY%"
    done
done

echo ""
echo "Done! Results in: $OUTPUT_FILE"
echo "Total rows: $(wc -l < $OUTPUT_FILE)"
EOF

chmod +x ~/extract_results.sh
echo "Extract script created!"
