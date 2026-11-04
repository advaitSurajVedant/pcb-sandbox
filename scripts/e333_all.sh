#!/bin/bash
# E333 step 2: 6 sessions (3 boards x plain/whole) in parallel, 300 s each; foreground (waits).
cd /home/advait/pcb-sandbox
for B in kitspace_Control_20Board karabas-nano_karabas-nano-revB srambo_1_srambo_1; do
  for A in plain whole; do
    python3 scripts/e333_run.py $B $A 300 >/dev/null 2>&1 &
  done
done
wait
echo done
