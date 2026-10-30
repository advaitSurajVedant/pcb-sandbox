---
name: plan-board-zero-under-cap-shorter-than-fr-pass
description: A finisher arm read "0 on Aleste" under a 400 s call cap while Freerouting's first pass there takes ~312 s (E242) — check per-pass time vs the cap before reading 0 as no effect
metadata:
  type: feedback
---
A zero on a big board can be the cap, not the idea. E242 (via-spot finisher) kept 12 of 130 via opens on 120-channel/PSLab (random 0) but 0 on Aleste, where the foreground 600 s call limit forced a 400 s Freerouting cap; E094 had measured ~312 s for Aleste's first pass alone, 10% line 989 s.

**Why:** the builder ran every arm foreground to fit one call; the biggest board (100 of 130 targets) got ~1 pass and "changed nothing" read like a NO-GO on the idea.

**How to apply:** when a spec puts a big board (Aleste, karabas) in foreground arms, check its known Freerouting pass time (exp lessons E094/E105) against the cap; if the cap is under ~2 passes, spec a gpu-run job (runner under router/, committed a step earlier) with time arms (10% line and 2x) and a per-pass log. Follow-on: E245. See [[plan-foreground-spec-check-route-runtime]], [[plan-launch-spec-gpurun-scripts-dir-refused]].
