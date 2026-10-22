---
name: v40-screen
description: pcb-16b5 word GAIN 10-22 10:20 (last-line reader wrapper); r2+r3 job e11-v40-r23-20261022-101621 (~14:45); NEXT gain_e11.py gain_v40.json — line_gain will be NO (Horticulture lost in r1, no excusal)
metadata:
  type: project
---
Cycle 20261022-100351-c1: screen word GAIN (carrying A + B; Horticulture lost but excused; 45 vs 43). The frozen
word_v40.py crashed: its read_log json.loads'd EVERY '{"router"' line and ponchoeduciaaiot had 30 glued lines
(JSON + "retry N: ..." on one line). Its RULES use only the last line, so word_v40_lastline.py monkeypatches read_log
(frozen file untouched) and adds a "Reader:" note to the report. v42 was not pending -> launched v40 r2+r3 in ONE plan
(make_plan_conf.py loads make_plan.py via importlib under its own name: a plain `import make_plan` collides with
pcb-9f4t's make_plan_rep import -> circular import).
Confirm tool = scoreboard/tools/gain_e11.py (3 e11 runs vs 3 e10 bar runs; gained = C & N, flippers count nothing,
lost = E - C, no excusal). Frozen with cfg/test/control in runs/referee/pcb-16b5/frozen_conf.sha256 (root paths).

**Why:** a parser that reads more than its rule names can crash on lines the rule never uses; a cfg's "out" stem
must not equal the cfg's own name (with_suffix(".json") overwrote control_r1x3.json).
**How to apply:** next step: `sha256sum -c runs/referee/pcb-16b5/frozen_conf.sha256`, then
`uv run python scoreboard/tools/gain_e11.py runs/referee/pcb-16b5/gain_v40.json`; NO -> append `fr-keepout@v40 da9944f`
to evaluated.txt (by a small script) and report; v42 screen = copy this prep (lead's pre-rule on the bead).
Related: [[v39-screen-prep]].
