---
name: plan-stop-line-unequal-pipelines
description: A stop line read on arms that ran different stages (E279 s3: retry skipped in lanes-ON only, 6 vs off 0, line > off+5) is not a clean stop; spec "same stages in both arms" in every gate
metadata:
  type: feedback
---

E279 s3 (10-31): after the trim fix, srambo final unconnected 6 lanes-ON vs 0 OFF; stop line "> off + 5" missed by 1. But the ON run skipped the retry stage "for time" while OFF had it, and 14 legalize shorts from the fix were still untraced. I continued one last step (pcb-okbs) with the same line, both arms on the same stages.

**Why:** a gate that compares a shorter pipeline against the full one measures the skipped stage, not the change; stopping on it would kill the main bet on a confound, continuing without a rule would game the line.

**How to apply:** every gate/stop line spec says "same seed, time AND stages in both arms (no stage skipped)". When a builder reports a stop on unequal arms, continue once with the same line, never a looser one; if the rerun still misses, stop. Related: [[plan-join-spec-simplified-check-impl-before-stop]], [[plan-ratio-stop-line-confounded-by-completion]].
