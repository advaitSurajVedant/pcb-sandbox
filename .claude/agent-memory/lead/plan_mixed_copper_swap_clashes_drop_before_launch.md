---
name: plan-mixed-copper-swap-clashes-drop-before-launch
description: Swap inputs mixing our bundle copper with the designer's clashed on 11 of 13 (E229 S1 31 shorts, 57 crossings) → drop clashing designer nets via a scripts/ pre-pass, launch committed router/ job unchanged (10-30)
metadata:
  type: feedback
---
Inputs that mix two sources of locked copper (ours laid without the other's nets present, plus the designer's) overlap: E229's 13 one-bundle swaps on P8000 had new crossings/shorts in 11 of 13 (S1 57/31, S2 60/28, S9 38/10). Routed as they were, every board would carry locked shorts, so its opens could not be compared with the legal designer-all run (8 opens).

**Why:** the builder's copy-DRC table showed it before launch; the launch task I had written would have spent ~2 h of routes on illegal boards.

**How to apply:** before launching any mixed-copper route (swaps, ceilings, hand-offs), read the copy-DRC table. Remove the other source's nets that the tested copper hits (their re-route cost counts against the tested part). gpu-run refuses when router/ or eval/ differ from the commit, but it runs in the working tree (cd ROOT): so a same-step pre-pass goes in scripts/, writes inputs under runs/, and the committed router/ job runs unchanged with --out pointing there (all inputs must exist, or the job rebuilds the old ones). While a job runs, the next task must not edit the router files it re-imports per board. See [[plan-launch-spec-gpurun-scripts-dir-refused]].
