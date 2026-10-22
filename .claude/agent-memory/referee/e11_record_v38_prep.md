---
name: e11-record-v38-prep
description: e11 recorded 10-22 (guard e11_tree_rule.py); v38 e11 screen LAUNCHED 10-22 00:54 (job e11-v38-r1-20261022-005438), rules frozen in screen_e11.py before launch
metadata:
  type: project
---
10-22 c001105: eval/RELEASES `e11 88a24b80 88a24b80 comms/rfc/2026-10-21-e11-release.md`; guard
scoreboard/tools/e11_tree_rule.py (content sha c50c607b, 1558 files); test_e11_tree_rule.py.

10-22 c004546 (pcb-zbd6): gate ok, ONE bare gpu-run e11-v38-r1 (ends ~02:45). Screen tool written + hashed BEFORE
launch: scoreboard/tools/screen_e11.py (sha 72bcd9fc), cfg runs/referee/pcb-zbd6/screen_v38.json (sha 2e1a7903).
Shape: candidate e11 (own check_e11 via e11_tree_rule), bar = 3 stored e10 runs via e10_tables.check_identity;
asserts |every| 43 + flippers {wavegen, hm-mod-rpi-rtc} + bar mean .982213; pours from tiers.detail.added_zones
(uuid, net, layers, ok, why). Tests runs/referee/pcb-zbd6/test_screen_e11.py (7) + neg_cfg refusal.
NEXT: after the job, verify both shas, then run screen_e11.py on the cfg and publish the word (GAIN -> lead orders r2/r3).
Lesson: write + hash a screen tool BEFORE the launch (rows land live), test it on the bar's own rows and edited copies.

Champion write pcb-l0hq step 1 DONE 10-22: champions.json suites[dev-v2-rs2] = v37 provisional (writer
runs/referee/pcb-l0hq/write_champion_v37.py). Step 2 (pin-v37) waits for the lead's order; bead deferred.
