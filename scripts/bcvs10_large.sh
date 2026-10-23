#!/bin/bash
# core-only run on the 3 other large boards in parallel (step 10); summaries to step10/<board>.out
cd /home/advait/pcb-sandbox
for b in pcbench__karabas-nano_karabas-nano-revB pcbench__kitspace_120-channel-test-board pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator; do
  timeout 590 scripts/bcvs10_prof.sh $b $b > runs/builder/bundle-core/step10/$b.out 2>&1 &
done
wait
for f in runs/builder/bundle-core/step10/*.out; do echo $f; grep -o 'BUNDLE_CORE_SUMMARY.*' $f | cut -c1-200; done
