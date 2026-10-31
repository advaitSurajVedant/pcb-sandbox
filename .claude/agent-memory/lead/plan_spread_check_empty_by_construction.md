---
name: plan-spread-check-empty-by-construction
description: E290 spread stop line "best within 1 open of kept" was true by construction (kept = min of 1-4 candidates); spec spread as max-min over many diverse candidates, and make the data (E292) before a placement model
metadata:
  type: feedback
---

A spread/headroom stop line that compares "best candidate" with "the one the search kept" is empty when the search keeps its best by construction (E290 s1: 18/18 "within 1 open", joint-search-v5 routes only 1-4 placements per board, 135 stored, routed boards not kept). It said nothing about placement headroom.

**Why:** the stop fired on a tautology and nearly closed the placement-learning line without measuring it; the real gap was missing data.

**How to apply:** spread = max minus min over many DIVERSE candidates (seeds + stronger moves), and best vs the champion's kept on a fresh set; when the stored data has < ~10 candidates per board, the next step is a diagnose that makes labelled data (E292: 16 placements x 8 boards, routed + autopsy causes + HPWL/RUDY), not a stop of the idea. Related: [[plan-check-what-counter-counts-before-dropping-step]], [[plan-own-run-labels-density-first]].
