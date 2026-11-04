#!/bin/sh
cd /home/advait/pcb-sandbox
uv run python router/e346_run.py --arms SR --procs 16 > runs/builder/e352/s2_SR.log 2>&1
uv run python router/e346_run.py --arms SF --procs 16 > runs/builder/e352/s2_SF.log 2>&1
