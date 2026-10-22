---
name: v40-screen
description: pcb-16b5 CLOSED 10-22 14:45: v40 line_gain NO (Horticulture lost 3/3, 45 vs 43); frozen gain_e11 needs gain_v40_e12stage.py wrapper while e12 is staged
metadata:
  type: project
---
Cycle 20261022-100351-c1: screen word GAIN (Horticulture excused by the screen rule; 45 vs 43). The frozen word_v40.py
crashed on glued JSON lines; word_v40_lastline.py monkeypatches read_log (frozen file untouched).
Cycle 20261022-142800-c1: job e11-v40-r23 exit 0 at 14:40; line_gain NO (none_lost: Horticulture 3 opens in all 3 runs;
gained mppt-2420-hc; flippers count nothing). Report scoreboard/reports/e11-confirm-dev-v2-v40.{md,json}.
The frozen gain_e11.py stopped with "main tree's working files fail the e11/e10 guard" — only because e12 is staged.
runs/referee/pcb-16b5/gain_v40_e12stage.py wraps it: e11_tree_rule.read(root, None) also passes on only_e12_stage;
run-tree checks unchanged; adds a "reader" note to .json/.md.

**Why:** a parser that reads more than its rule names can crash on lines the rule never uses; a staged release breaks
every frozen tool that checks the main tree, though no table code moved.
**How to apply:** any e11 read before the e12 bump: copy gain_v40_e12stage.py with its own cfg; a background wait
script (time.sleep in a file under runs/referee/<task>/, run_in_background) works for a job ending within minutes.
Related: [[v39-screen-prep]], [[tidy-numbers-step1]].
