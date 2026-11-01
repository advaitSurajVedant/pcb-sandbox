---
name: plan-check-launcher-line-before-job-trust
description: A spec'd launcher change (E297 p0 -> best) was skipped and the job launched anyway; rg the launcher's kinds line at PLAN, stop + resume + chain the main bet first
metadata:
  type: feedback
---
Two PLANs (17:30, 17:36) spec'd E297's noise launcher switch ("model","wl","p0") -> best; the builder launched the 72-job run without it, so the stop line (best stays best) could not be read, and it held the builder slot E298's srambo route needed.

**Why:** a job's handoff says "launched" but not that the spec'd change is in; a missing kind is only seen in rows.jsonl or the launcher line.

**How to apply:** at PLAN, when a running job decides a stop line, rg the launcher's key line (kinds/env/args) and head the first rows. If wrong: --stop, fix with append + resume (skip done rows; 'w' mode truncates), and chain the main bet's short route FIRST in the same gpu-run (router/chain_*.py). Related: [[plan-noise-test-reroutes-oracle-best]], [[plan-slot-held-chain-two-jobs]].
