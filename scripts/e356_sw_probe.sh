#!/bin/sh
cd /home/advait/pcb-sandbox
timeout 580 python3 router/e356_sw.py --arms SW0,SW1 --boards srambo_1_srambo_1 2>&1 | tail -5
tail -2 runs/builder/e356/sw/rows.jsonl | cut -c1-600
