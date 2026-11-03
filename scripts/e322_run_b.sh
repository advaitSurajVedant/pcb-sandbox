#!/bin/bash
# E322 variant: steeper present-use ramp (PF0=3, x2 per pass)
export PF0=3 PFG=2 TAG=_b
cd /home/advait/pcb-sandbox
bash scripts/e322_run.sh
