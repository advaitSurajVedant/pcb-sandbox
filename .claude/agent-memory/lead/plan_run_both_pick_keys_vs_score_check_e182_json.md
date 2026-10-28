---
name: plan-run-both-pick-keys-vs-score-check-e182-json
description: Before a run-both verdict, read each board's s0/e182.json (pick, keys per route) against results.jsonl; E189 v54 kept the worse route on 2 boards plain v40 cleans
metadata:
  type: project
---
In the v54 scoring run (E189, 2026-10-28), the per-board pick record `s0/e182.json` showed keys
[shorts, opens, errors] per route: flypi v40 [0,8,1] vs plan [0,1,0]; Horticulture both [0,207,*]. The pick kept the plan,
and both scored 1 open, while plain v40 is clean on both. Aleste wrote no e182.json and no board (9912/9912 s).
The route folders are in `s0/e182_arms/{v40,plan}` (rules files, log.json present).

**Why:** the pick's count is not the Referee's count (pre-pour or other rules); this is the third time the run-both
pick was the failing part (E176, E182, E189).
**How to apply:** for any run-both version, at the early check compare e182.json keys with results.jsonl tiers on
boards plain v40 cleans; spec fixes so the pick uses the e14 score of both finished boards (E195 measures it). Also
check that a timed-out board still writes its best route. See [[plan-harness-pick-key-prepour-keeps-illegal-arm]].
