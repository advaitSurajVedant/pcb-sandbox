#!/bin/bash
# usage: v46_launch.sh route|score ; h1 h2 h3 (Horticulture), w1, s1; budget 600
M=$1
O=runs/builder/fr-keepout-v46/ON
mkdir -p $O/h1 $O/h2 $O/h3 $O/w1 $O/s1
H=Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4
uv run python scripts/v46_fast.py $M $O/h1 600 0-3 $H > $O/h1.$M.out 2>&1 &
uv run python scripts/v46_fast.py $M $O/h2 600 4-7 $H > $O/h2.$M.out 2>&1 &
uv run python scripts/v46_fast.py $M $O/h3 600 8-11 $H > $O/h3.$M.out 2>&1 &
uv run python scripts/v46_fast.py $M $O/w1 600 16-19 wavegen_waveform-generator > $O/w1.$M.out 2>&1 &
uv run python scripts/v46_fast.py $M $O/s1 600 20-23 74Logic_SA_ADC_SA-ADC > $O/s1.$M.out 2>&1 &
wait
