---
name: plan-builder-works-where-free-check-long-bundle
description: Builder's "build works where ends are free" rested on a 0.9 mm trivial bundle; the one long built ribbon (J6-U2) clashed 5-7/net (E470 s1). Also mm gate unreachable when our hop is direct.
metadata:
  type: feedback
---
When a builder says "the method works where the ends are free", check which built bundles back it: E470 s1's claim rested on U1-U2 (0.9 mm lanes); the only long ribbon built (J6-U2, 20 mm) had 5-7 own clashes per net, and the J5-RN5 clashes came from fans on through-hole pins (needless, known since E469 s2).
**Why:** a trivial bundle passing hides that the real construction still fails; re-imported known defects waste a step.
**How to apply:** per-bundle table before accepting the claim; next bead fixes known defects first (TH no fans) and orders a cheap discriminating sub-check (designer side clear?) before the full build. Read the designer mm per bundle before setting a mm gate: J5-RN5 is a 1.8 mm direct hop vs designer 242 mm, so 650/845 was unreachable by construction → report-only. See [[plan-nogo-on-substitute-mechanism]].
