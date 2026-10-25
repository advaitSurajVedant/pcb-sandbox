#!/bin/bash
# E088: E087 replay with the new core rules; one board per call. Results: runs/builder/e088/replay/<board>.json
cd /home/advait/pcb-sandbox
mkdir -p runs/builder/e088/replay
sed 's#runs/builder/e087"#runs/builder/e088/replay"#' scripts/e087_replay.py > scripts/e088_replay.py
timeout 540 /usr/bin/python3 scripts/e088_replay.py "$1" 2>&1 | grep -v -e swig -e Debug | tail -3
