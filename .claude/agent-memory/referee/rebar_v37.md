---
name: rebar-v37
description: pcb-d5az CLOSED 10-22: v37 re-bar stopped at run 4 row 20 (amended stop rule); v40 line_gain YES 45 vs 42; v40 = provisional router champion on dev-v2-rs2
metadata:
  type: project
---
CLOSED 10-22 18:58 PDT (cycle 20261022-183959-c1). Job rebar-v37-20261022-180717 stopped 18:52 after the lead's
amended stop rule (partial run counts: a board with a new row must be clean in it, one without keeps its 3-run status).
Reader runs/referee/pcb-d5az/read_amended.py: snapshot write-once of the worktree's partial results.jsonl, then the
frozen gain_e11.decide on bars [r1, r2, r3, r4c] with r4c = run-4 rows + r1's rows for missing boards (same E, union
and T0/T1 "ANY bar run" as the amendment). Verdict yes: bar 42 (25/10/7), v40 45 (26/11/8), mppt gained, lost 0.
champions.json dev-v2-rs2 = fr-keepout@v40 (write_champion_v40.py). Follow-up pcb-gpui (noise file + noisy re-runs).

**Why:** a partial run cannot go into the frozen tool's cfg (tally needs 56 rows); composing it with an earlier run's
rows keeps decide() frozen and exact. A mixed-list mean T2 is not a suite mean, so require the floor against both.
**How to apply:** a mid-run stop = snapshot once, compose, control with an empty partial (must equal the stored
verdict), freeze the hash, then read. A partial run's rows live in the job worktree (runs/wt/<name>/runs/eval/...),
not runs/eval/. e10_tables._e11_live reads e11_tree_rule.read: patch the stage guard BEFORE the bar identity checks.
tools/gpu-run refuses from a non-root cwd: `cd` back in its own call first.
Related: [[v40-screen]], [[tidy-numbers-step1]].
