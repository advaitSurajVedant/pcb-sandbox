#!/bin/bash
# usage: v44_launch.sh TAG [EXTRA...] ; h1 h2 w1, budget 600
O=runs/builder/fr-keepout-v45-trim/$1
shift_tag=$1; shift
mkdir -p $O/h1 $O/h2 $O/w1 $O/s1
H=Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4
uv run python scripts/v45t_fast.py $O/h1 600 0-3 $H "$@" > $O/h1.out 2>&1 &
uv run python scripts/v45t_fast.py $O/h2 600 4-7 $H "$@" > $O/h2.out 2>&1 &
uv run python scripts/v45t_fast.py $O/w1 600 16-19 wavegen_waveform-generator "$@" > $O/w1.out 2>&1 &
uv run python scripts/v45t_fast.py $O/s1 600 20-23 74Logic_SA_ADC_SA-ADC "$@" > $O/s1.out 2>&1 &
wait
