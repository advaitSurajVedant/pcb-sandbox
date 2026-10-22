#!/usr/bin/env bash
for b in RASPMINI_RASPmini kitspace_PIS; do
  python3 scripts/tidy_vc_probe.py "$b" base
  for v in 200 1000; do python3 scripts/tidy_vc_probe.py "$b" "vc${v}" "--router.scoring.via_costs=${v}"; done
done
