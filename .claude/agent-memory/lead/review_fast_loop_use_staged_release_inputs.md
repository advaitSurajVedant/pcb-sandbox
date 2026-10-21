---
name: review-fast-loop-use-staged-release-inputs
description: When a staged release rewrites input rule files, a builder fast loop specced on old inputs must overlay the staged files before launch
metadata:
  type: feedback
---

A line whose bar is "champion under the next release" needs its fast loop to run on that release's INPUTS, not only
its budget. e10 = 600 s + designers' wide widths; pcb-n67j's fast loop was specced on e9 cases, but 8 of its 18
boards get wide nets in e10, so its cluster would miss width errors.

**Why:** the cluster names the line's first change; a cluster read on old rules aims at the wrong failures.

**How to apply:** at REVIEW, when the Referee stages a release that rewrites rule files, set-intersect the builder's
fast-loop boards with the boards the release changes (e.g. rg the frozen rs suite's input.rules.json for the new key),
and append a bead addendum before the launch step: copy cases, overwrite only the files the release rewrites, add the
new failure kind as its own cluster. Related: [[plan-check-lever-evidence-on-base-version-runs]].

PLAN c20261020-165802-c1 (pcb-e8ir step B): when speccing the ON launch, copy the OFF job's runs/jobs/<id>/cmd.txt (same --src-root overlay, --workers, budget) into the bead word for word, adding only the switches; my earlier step-B note had left out --src-root.
