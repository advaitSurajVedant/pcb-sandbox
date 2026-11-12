---
name: plan-own-lay-nogo-measure-designer-pattern-plus-ceiling
description: Own lay hit pre-registered NONE (E516 s2) and builder proposed a new lay inferred from "designer 0 vias" → stop, diagnose the designer's per-wire pattern + re-run oracle ceiling vs current router before a new core lay (E517)
metadata:
  type: project
---
E516 s2 (11-12): own fat one-layer ribbon laid 2/8 P8000 blocking bundles, none of the 2 blocking 12/17. Builder's
"designer twists by layer at TH pins" was inferred from 0 vias, not measured. Pre-registered NONE → stopped E516.
Opened diagnose E517 (budget 2): s1 no-job TWIST/CORRIDOR on designer copper; s2 ceiling job (designer fixed/movable v
plain on champion; E227 was v40: 8/7 v 18). E513 rings alone already gave P8000 19→8 in interim, so ceiling may be gone.
**Why:** a builder's suggested next lay rests on an inference; and an old oracle number (E227, v40) may not hold
against the current router plus a rival fix.
**How to apply:** after an own-lay NONE, measure the designer's pattern on the failing bundles and re-check the oracle
ceiling against the current best (incl. any running rival fix) before a new core lay; drop the void own arm from the job.
Related: [[plan-oracle-ceiling-vs-champion]], [[plan-prewritten-branch-check-against-data]].
