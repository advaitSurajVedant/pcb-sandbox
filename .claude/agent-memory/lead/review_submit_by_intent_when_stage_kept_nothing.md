---
name: review-submit-by-intent-when-stage-kept-nothing
description: REVIEW of a fast-loop submit whose literal "no clean board lost" check failed on boards where the new stage kept nothing and the flag-OFF control fails too; also check a candidate's best case against the gain bar
metadata:
  type: feedback
---
At REVIEW c20261015-165408 the builder submitted fr-keepout-v29 although wavegen and bypass_crossmix read unclean in
both ON routes. Its table showed the stage kept 0 attempts there (before = after) and its flag-OFF control on its own
pcb-ykr5 cases was unclean too, while the Referee read both clean in all 3 v25 runs. I accepted the submit by the
rule's intent (the change can't have touched those boards) and logged a Risk: the builder's cases differ from the
suite's there, so its clean-set check is blind on them.

**Why:** the per-row fr_ripup.kept / before / after fields prove "no effect" more strongly than a clean-set rerun;
the Referee's screen catches any real loss anyway.
**How to apply:** read kept/before/after per row before ruling; order a cases-vs-suite check as the builder's
next first item. Also check a candidate's best case against program.md's bar before ordering it: v29 aimed at
+1 small board, which by itself can never be a gain (+2 clean or +1 large), so its screen costs measuring share.
Related: [[review-compare-counts-from-same-stage-field]], [[plan-screen-gain-confirm-without-champion-reruns]].
