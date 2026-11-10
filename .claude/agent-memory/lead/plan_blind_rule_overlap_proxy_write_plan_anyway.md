---
name: plan-blind-rule-overlap-proxy-write-plan-anyway
description: E488 s1 blind 1-layer rule missed designer overlap gate (22% v 70%) → next rule step writes its route as a held plan anyway; real test is held arm vs plain
metadata:
  type: feedback
---
A "within 3 mm of the designer" overlap gate on a blind bus rule is a proxy. What the idea needs is: a planner-built bus, held, beats plain on opens (E485 our held bus 50 vs 45 plain; designer's 31).
**Why:** E488 s1 rule hit 22% overlap but 42 crossers vs designer 252; overlap alone would have thrown away a route nobody tested in a job.
**How to apply:** spec rule steps to output the overlap table AND a held-bus plan file of the best route, so a later Aleste arm can hold it vs A/A2. On a blank board, per-layer cost may come only from pads (SMD per layer, TH both) + pin lines + via cost. Launch the job before any no-job work in the same step, with nothing new under router/ ([[plan-gpu-run-launcher-under-router-committed]]).
