---
name: plan-compare-same-measure-same-boards
description: STATUS compared E343's ".473" (mean wire-length coverage, 34 lay boards) with v40's bundle score .483 (side-by-side, dev-v2) as "47% vs 48%"; E345 showed .473 is not the bundle score (side-by-side pooled .230)
metadata:
  type: feedback
---
Before putting two numbers side by side in STATUS or a gate, check both are the same measure on the same boards.

**Why:** 11-04 06:53 STATUS said "even perfect paths keep less than the plain router (47% vs 48%)". E345 found .473 was mean coverage (our wire mm / designer wire mm on bundle nets) on the 34 lay boards; the brief's .483 is the 8.5 bundle score (side-by-side mm) on dev-v2. Replay's real side-by-side was .230 pooled.

**How to apply:** when a builder number is called "kept" or "coverage", ask which script computes it and on which boards; gates for the core use side-by-side (tools/autopsy.py bundles) on named boards. Related: [[plan-judge-variant-against-champion-not-parent]].
