---
name: plan-stop-line-check-per-bundle-on-changed-bundles
description: Before applying a bundle-score stop line, split kept mm into the bundles the change touched vs the rest (E258 s1 stand-in bundles 284.5 -> 0.0 = bug, others 744 -> 777)
metadata:
  type: feedback
---
A board-total kept-mm stop line (E258: kept < 1519 -> stop) hid that the bundles the change touched counted 0.0 mm after the split (v40 284.5 of 421.6 designer), while untouched bundles rose 744 -> 777. Wires split at fixed offsets along one path cannot honestly count 0, so it is a split or count bug, not evidence against the idea.

**Why:** the total mixed rerun noise and a bug on the changed bundles; stopping by the total would have killed an idea whose core part (FR routes 4/4 wide stand-ins) worked.

**How to apply:** at PLAN, when a bundle exp misses its kept-mm bar, run a 20-line per-bundle split (changed vs untouched; runs/lead/e258_perbundle.py pattern using scripts/e255_split.run with rt_override; board name needs the pcbench__ prefix from plan.json) before stopping. Changed bundles ~0 -> next bead part A = find the count/split bug; spec a same-seed control run. Related: [[plan-join-spec-simplified-check-impl-before-stop]], [[plan-new-counter-check-totals-before-rule]].

**Outcome (s3, 10-31):** confirmed a bug: the build moved bundle pads to the stand-in net, so pad-less nets vanished on save and split wires got net 0 (count skips net-less tracks). Fixed: stand-in bundles 284.5 -> 409.3 of 421.6 designer, 3-board total 1040 -> 1192. The per-bundle split saved the first core idea to beat v40 on the bundles it touches; budget extended 4 -> 6 for coverage (stubs) + same-seed control.
