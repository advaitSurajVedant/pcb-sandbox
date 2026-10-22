#!/bin/bash
# usage: v42_launch.sh TAG ; 3 Horticulture + 5 controls, 2 CPUs each on 0-7,16-23
O=runs/builder/fr-keepout-v42/$1
mkdir -p $O
H=Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4
i=0
cpus=(0,1 2,3 4,5 6,7 16,17 18,19 20,21 22,23)
for k in 1 2 3; do mkdir -p $O/h$k; uv run python scripts/v42_fast.py $O/h$k 530 ${cpus[$i]} $H > $O/h$k.out 2>&1 & i=$((i+1)); done
for b in AmpOne_dev-AmpOne pwm-2420-lus_pwm-2420-lus mppt-2420-hc_mppt-2420-hc tiny-8088_Computer kitspace_Control_20Board; do
  mkdir -p $O/c$i; uv run python scripts/v42_fast.py $O/c$i 530 ${cpus[$i]} $b > $O/c$i.out 2>&1 & i=$((i+1))
done
wait
