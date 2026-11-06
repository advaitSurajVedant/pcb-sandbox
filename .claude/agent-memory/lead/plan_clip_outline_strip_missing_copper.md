---
name: plan-clip-outline-strip-missing-copper
description: Clipped window re-route (E387) gained new DRC on 12/12 windows; outline 1.5 mm past the lifted box leaves a strip with no outside copper → diagnose where marks fall before any learner uses the harness (E390)
metadata:
  type: project
---
E387 s2 (11-05): lifting the whole clip box cured dangling stubs but 0/12 windows came back whole without new DRC (3/12 whole). Builder's suspect: OUTSET=1.5 mm outline beyond the box; the strip's outside copper is absent from the small board, FR routes there, pasted wires hit real copper.
**Why:** a learner scoring router settings per window (E389) on this harness would learn from spurious shorts.
**How to apply:** gate any window-based learning on "whole AND no new DRC" from the harness first; E390 tests strip copper as fixed obstacles. Related: [[plan-window-reroute-needs-clipped-board]].
