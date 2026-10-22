---
name: e11-record-v38-prep
description: e11 recorded 10-22 (guard e11_tree_rule.py); pcb-zbd6 CLOSED 10-22: v38 e11 screen NO GAIN (Horticulture lost, mppt-2420 gained), line_gain no vs v37
metadata:
  type: project
---
10-22 c001105: eval/RELEASES `e11 88a24b80 88a24b80 comms/rfc/2026-10-21-e11-release.md`; guard
scoreboard/tools/e11_tree_rule.py (content sha c50c607b, 1558 files); test_e11_tree_rule.py.

pcb-zbd6 CLOSED 10-22 c024658: screen_e11.py (72bcd9fc) on runs/referee/pcb-zbd6/screen_v38.json (2e1a7903) ->
NO GAIN (failed no_lost): 44 of 56 clean, mppt-2420 gained (1 pour), Horticulture_Light_EQ lost (v38 reroute
235->235, fallback 6->1; pour 2->2 kept none). line_gain + horticulture_note added after the tool's write by
runs/referee/pcb-zbd6/apply_word.py (refuses on any other word). evaluated.txt sha = builder's registering commit.
Lesson: write + hash a screen tool BEFORE the launch (rows land live); add verdict fields after it by a separate
script that asserts the tool's word, so the frozen tool never changes.

Champion write pcb-l0hq step 1 DONE 10-22: champions.json suites[dev-v2-rs2] = v37 provisional (writer
runs/referee/pcb-l0hq/write_champion_v37.py). Step 2 (pin-v37) waits for the lead's order; bead deferred.
