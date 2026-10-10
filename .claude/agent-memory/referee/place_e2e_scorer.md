---
name: place-e2e-scorer
description: End-to-end placement scorer (e6 draft) facts that are not in the code - pinned router trees via git archive in the sandbox, the clean-pass ceiling on place-v1, how rows read
metadata:
  type: project
---
The end-to-end scorer (eval/e2e.py, eval/place_suite.py, pcb-n03 step 2a, 2026-10-09) is e6 draft: every number
from it is informational until the human releases e6 with place-v1.

- Pinned router in a foreground (sandboxed) run: `git worktree add` needs a writable .git, so it only works under
  tools/gpu-run. `git archive` into runs/eval/_trees/ plus `uv run` inside that directory works in the sandbox (uv
  builds the tree's environment from its cache, no network). The router imports eval.*, so a pin is two commits:
  the router's and the evaluator's (e5 line = 55827e7).
- place-v1 clean-pass ceiling: the two Teensy-3.5-Breakout-Boaard references have courtyards_overlap between FIXED
  parts (T3 12 and 17 on the routed reference, 0 pairs with a free part). No placement can be clean there: at most
  33 of 35 until the lead decides pcb-p73 (drop them, accept the ceiling, or change T3 by the e6 request).
- Reading a row: P0 fail = T2 0.0 and T0 false, router not run. Router failure or time cap on a P0-pass board =
  T2 None (counted as 0 in mean T2, listed under router_failed / censored), never a pass.
- A run id is tied to its source, commit, command, pin and manifest hash: a change needs a new id.

**Why:** step 2c and the hidden-test script reuse this; the ceiling changes how the headline must be reported.
**How to apply:** report the clean-pass rate with its ceiling next to it; rebuild nothing by hand in _trees (tree()
verifies every file on each call). Related: [[place-p0-calibration]], [[pcbench-input-errors]],
[[gpu-run-detached-eval]], [[bash-permission-check]].
