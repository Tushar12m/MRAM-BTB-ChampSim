#!/bin/bash
CHAMPSIM_DIR=~/ChampSim-master-BTBX
SET_SIZES=(512 1024 2048 4096)
SOFT_LATENCIES=(3 4 5 6)
HARD_LATENCIES=(7 9 11 13)

cd $CHAMPSIM_DIR

# Pre-flight checks
echo "=== Pre-flight checks ==="
if [ ! -f "btb/convBTB_mlc_varlatency.btb" ]; then
    echo "ERROR: convBTB_mlc_varlatency.btb missing"
    exit 1
fi

MLC_CHECK=$(grep -c "mlc_soft_latency\|mlc_hard_latency\|is_soft_way" \
    btb/convBTB_mlc_varlatency.btb)
echo "BTB file MLC lines: $MLC_CHECK (need >= 6)"
[ "$MLC_CHECK" -lt 6 ] && { echo "ERROR: BTB file incomplete"; exit 1; }

MAIN_CHECK=$(grep -c "mlc_soft_penalty_cycles + mlc_hard_penalty_cycles\|print_mlc_varlatency_report" \
    src/main.cc)
echo "main.cc MLC lines: $MAIN_CHECK (need >= 2)"
[ "$MAIN_CHECK" -lt 2 ] && { echo "ERROR: main.cc edits missing"; exit 1; }

echo "✓ Pre-flight passed"
echo ""

for idx in "${!SET_SIZES[@]}"; do
    SETS=${SET_SIZES[$idx]}
    SOFT=${SOFT_LATENCIES[$idx]}
    HARD=${HARD_LATENCIES[$idx]}

    echo "=============================="
    echo "Building: $SETS sets (soft=+$SOFT hard=+$HARD 16 ways)"
    echo "=============================="

    # Copy MLC instrumented file
    cp btb/convBTB_mlc_varlatency.btb btb/convBTB.btb

    # Inject set size and 16 ways
    sed -i "s/btb_partition\[0\]\.init_btb([0-9]\+, [0-9]\+)/btb_partition[0].init_btb($SETS, 16)/" \
        btb/convBTB.btb

    # Verify: must show 16 ways
    CONFIG=$(grep "btb_partition\[0\]\.init_btb" btb/convBTB.btb | grep -v "//" | head -1)
    echo "Config: $CONFIG"
    if ! echo "$CONFIG" | grep -q "init_btb($SETS, 16)"; then
        echo "ERROR: sed failed to set $SETS, 16"
        exit 1
    fi

    make clean > /dev/null 2>&1
    ./build_champsim.sh hashed_perceptron convBTB \
        no next_line spp_dev no lru 1 2>&1 | tail -4

    BINARY="bin/hashed_perceptron-convBTB-no-next_line-spp_dev-no-lru-1core"
    if [ -f "$BINARY" ]; then
        mv $BINARY bin/champsim_mlc_varlat_${SETS}sets
        echo "✓ Built: champsim_mlc_varlat_${SETS}sets"
    else
        echo "✗ BUILD FAILED"
        make 2>&1 | grep "error:" | head -5
        exit 1
    fi
    echo ""
done

cp btb/convBTB.btb.clean_backup btb/convBTB.btb
echo "✓ Restored clean convBTB.btb"
echo ""
echo "=== All MLC Binaries ==="
ls -la bin/champsim_mlc_varlat_*
