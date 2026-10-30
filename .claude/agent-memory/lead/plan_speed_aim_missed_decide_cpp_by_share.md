---
name: plan-speed-aim-missed-decide-cpp-by-share
description: Speed step missed its x-fold aim (E210 A* 2.8x < 5x, ~0.5 s/call load/save floor) → last step = measured C/C++ call with a share bar, not another port
metadata:
  type: feedback
---
When a pure-Python speed-up misses its aim (E210 s6: fallback A* 2.8x vs 5x aim; ~0.5 s per call is pcbnew load/save that no port removes), don't spec another port. Spec the last step as the answer to the owner's "C or C++?" in numbers: per board total time, Freerouting time, our own code left after the fast path; RFC for a compiler only if that remainder is >= 10% of some board's total.

**Why:** Freerouting is nearly all board time (Aleste 6718 s); a C++ port of a 3.6 s/call remainder saves little, and a toolchain RFC costs the owner a decision.

**How to apply:** speed experiments for D014-style questions end with a share table and a yes/no line; keep the new path behind an env flag and flip the default only with the next registered version (shared code under the scored champion). See [[plan-same-small-boards-lost-by-two-versions-tree-drift]].
