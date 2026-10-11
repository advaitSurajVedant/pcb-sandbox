---
name: rule-a-null-champion
description: Rule A (eval.compare.decide) passes none of the champion's own 3 runs on dev-v2 under e7 (measured 2026-10-11, pcb-7yts closed) - what that means when a rule A verdict reads inconclusive, and the tool pair to copy for the next null check
metadata:
  type: project
---

Measured 2026-10-11 (report scoreboard/reports/2026-10-11-rule-a-null-v21-e7.md, "measurement, no verdict"): on
dev-v2, condition 2 (not worse) fails for each single v21 e7 run, 3 of 3 against all 3 runs and 3 of 3 against the
other two; the clean share fails on all 6 lines (T2 too on one). dev-v1: 0 and 0, every interval exactly 0. Run c1's
clean-share line equals fr-keepout-v22's published one figure for figure (-.0238, -.0536 to 0, same 3 boards).

**Why:** a board's clean value is the share of its rows that are clean, so against a 3-run bar the 3 flip boards
(cat-trainer, deskbot, hm-mod-rpi-rtc) are fractions. On 56 boards ONE board lower by 1/3 moves the mean by 1/168 =
.00595, more than GATE_EPS .005, and the bootstrap's lower end lands there even when the mean is positive (c2, c3:
18 clean boards, mean +.0119, lower end -.0119).

**How to apply:**
- When a rule A verdict on dev-v2 reads inconclusive by condition 2's clean share, write beside it that the
  champion's own runs read the same (cite the report). It is a fact about the comparison, not about the candidate.
  Do not change or re-read the rule myself: a change is an evaluator release by request, and the lead decides
  whether to ask. See [[fix-version-verdict]].
- After a champion or bar change, repeat the null check before reading a rule A verdict: copy
  scoreboard/tools/rule_a_null_v21_e7.py (steps rules, run; control = the last published verdict out of the tool's
  own path) and runs/referee/rule-a-null/verify.py (raw rows, no eval.compare, --selftest). About 35 tool calls.
- Do not predict a bootstrap lower end from the mean or from clean counts: my guess (only the run with fewer clean
  boards fails) was wrong. Write the reading first, then run.
- Condition 2 has two parts (T2, clean share); T3 is not in it (eval/compare.py 170-171, PROTOCOL.md 164).
- JSON peeks in a bead that forbids inline python: `jq -c '<filter>' file` as one plain command.
