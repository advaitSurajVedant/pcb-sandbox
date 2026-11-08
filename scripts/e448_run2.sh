#!/bin/sh
cd /home/advait/pcb-sandbox
for flag in 0 1; do
  PCB_E448=$flag timeout 280 /usr/bin/python3 scripts/e448_search.py karabas-nano 2>&1 | grep -E "^##|draw done|Error" 
  /usr/bin/python3 -c "
import json;r=json.load(open('runs/builder/e448/rows_karabas_nano.json'));print('flag $flag laid',sum(1 for x in r if x.get('laid')),'of A',sum(1 for x in r if x['cls']=='A'))"
done
