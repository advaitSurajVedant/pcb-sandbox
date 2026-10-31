---
name: plan-own-run-labels-density-first
description: Own-router labels on designers' boards came out sparse twice (E285 tangled 4/296 bundles on 2/200 boards; E164 0-8 blocked per board) -> step 1 of a learn exp = density + validity stop line on ~6 boards before any label job
metadata:
  type: feedback
---

Before a learning experiment launches a label job from our own router's runs on designers' boards, its step 1 counts
positives per board on ~6 boards and checks the cheap label matches the full router (validity share), with written stop
lines (E287: < 1 positive per board or < 1 board in 3; validity < 40%).

**Why:** E285 built a labeller and ran 200 boards before learning only 1.35% of bundles were positives (2 boards); E164
found 0-8 wire-blocked opens per board on 24 boards and the plain crossing count already won. Sparse labels killed both.

**Sample where the failure lives:** E287 s1 hit its stop line on 6 boards of 50-300 connections (builder's picker took
the lower-middle size third: 0 wires opens, small boards route clean) while our wires opens are on big boards; validity
was skipped as "no snapshots" though the final-board autopsy (runs/autopsy/<run>/) has every open's cause. → continued
once (s3, 300-1500 conn + pool count). Spec the size band from the target boards and name the validity file.

**How to apply:** spec the density count in the first builder step of every learn exp on own-run labels; gate the big
label job also on the oracle diagnose that says the prediction would help (E287 gated on E286). See
[[plan-learning-headroom-before-training]], [[plan-designer-labels-exhausted-own-run-order]].
