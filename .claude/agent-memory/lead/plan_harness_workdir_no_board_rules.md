---
name: plan-harness-workdir-no-board-rules
description: Builder e143 harness copied only input.kicad_pcb into each work dir; router log.json board_rules {} and minima 0, so the "v40 arm" was not v40 (74Logic legalize deleted 1319 where Referee's v40 is clean)
metadata:
  type: feedback
---

Before trusting a builder harness's "v40 arm" numbers, read its per-board log.json: `board_rules`, `minima`, `legalize.deleted`, and list the work dir for input.kicad_pro / input.kicad_dru (the dataset dir runs/structure-freeze/dev-v2-rs2/<board>/ has them).

**Why:** E176 (2026-10-27) and E161, E155 all ran in runs/e143/<exp>/<board>/ with only input.kicad_pcb; every log had board_rules {} and min_clearance 0. The v40 arm then lost 74Logic (legalize deleted 1319; harness 226 open) and wavegen, which the Referee's v40 finishes clean. Earlier "harness v40 ≠ Referee v40" readings (E159 PSLab 137 vs 67, E161 74Logic 231) were blamed on load/par; missing rule files is a likelier common cause. Related: [[plan-par8-load-and-hook-drc-default-rules-read-void]], [[plan-harness-pick-key-prepour-keeps-illegal-arm]].

**How to apply:** In any spec that compares arms inside a builder harness, add: "copy the board's .kicad_pro and .kicad_dru next to input.kicad_pcb; check log.json board_rules is non-empty and matches a Referee log". If the gap is present, the comparison is between arms only, never against Referee numbers. When a fix for it (E176 with_rules) is unverified and the rerun is an hour-long job, put a foreground ≤2 min check (fix writes one board's real rules) in the launch step before the gpu-run call, not after the job.
