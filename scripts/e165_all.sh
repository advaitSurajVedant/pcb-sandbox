#!/bin/bash
cd /home/advait/pcb-sandbox
python3 -c "import json;[print(p['board']) for p in json.load(open('runs/builder/e164/pool.json'))]" | xargs -P 8 -I{} timeout 540 uv run python scripts/e165_label.py {} 420
