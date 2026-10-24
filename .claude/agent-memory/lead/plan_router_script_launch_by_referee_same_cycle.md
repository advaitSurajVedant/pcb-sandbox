---
name: plan-router-script-launch-by-referee-same-cycle
description: PLAN when a builder's router/ job script needs a fix before gpu-run (refuses uncommitted code) — builder fixes + dry-checks through every harness check, Referee reruns the dry check and launches it the same cycle
metadata:
  type: feedback
---
When a builder job script under router/ needs a fix, gpu-run refuses to start it until the driver commits (end of the
builder step), which costs a whole cycle. The Referee runs after that commit, so a P0 Referee task "launch only" can
start it in the same cycle. Its gate is a CHECK it runs itself (`--dry` in the foreground), never a marker file the
builder must write (pcb-hnsi waited on a dry_ok.txt nobody wrote).
Also: `uv run python router/x.py` puts router/ first on sys.path, so `from eval import ...` fails unless the script does
sys.path.insert(0, repo root); `-m` is not allowed by gpu-run. `--dry` must run AFTER the imports AND through the
harness's input checks (place_suite's suite sha256 check, view building) and stop only where routing starts: a wrapper
that edits suite files (e2e.input_rules on reference.kicad_pro) before the sha check fails every board.

**Why:** E071 lost 4 starts on 10-24 (P0 rules; import bug after a dry run that exited before the imports; marker-file
gate; sha check after the wrapper edited files). I nearly specced "builder launches" for fresh code again on 10:57.
**How to apply:** any "fix then launch" spec: builder fixes + dry, no gpu-run; Referee task blocked-by it reruns dry, launches.
Related: [[plan-rerun-spec-check-gpu-run-rules-else-foreground-shards]]
