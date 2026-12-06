#!/bin/sh
cd /home/advait/pcb-sandbox
python3 tools/lab.py version add joint-search-v10 --parent joint-search-v9 --exp E575 --like joint-search-v9 \
  --summary "joint-search-v9 with inner router changed from fr-keepout v40 to v74 (same 7 switches, explicit pin data/e575_pin_v74.json); placement unchanged" \
  --set route.router=fr-keepout-v74-pin
python3 tools/lab.py exp step E575 --note "step 3: v74 pin spec data/e575_pin_v74.json, version joint-search-v10 registered"
