---
name: plan-owner-rebar-yes-launch-at-cap-with-stop-rule-and-never-idle-lever
description: PLAN after the owner approves a re-bar (re-measure the champion) while measuring is at its cap — mechanical commit-count WHEN, a written gpu-run --stop rule, fold the pending release record in, and give the builder a Never-idle lever instead of idling
metadata:
  type: feedback
---
When the owner approves re-measuring the champion (an RFC turns "approved, not applied yet": that only means pcb had nothing to change in human-only files; the approval stands) and measuring is at the cap:
- Referee task with PART 0 = `git log --oneline <last builder/referee commit>..HEAD | rg -c '\]\[(builder|referee)\]'` >= N (N = steps until the oldest measure leaves the 20), idle below; the launch step also carries any pending release's closing parts (one measuring step for both).
- The owner's `tools/gpu-run --stop` needs a written rule: stop once a finished run already decides the verdict (e.g. bar board missed once AND the confirm tool reads YES on finished runs); poll-only steps are idle, not measuring.
- Don't idle the builder "until the re-bar": Never idle → a lever on the blocked version that is a gain whichever way the re-bar reads (v40 + cheap post-routing retry judged the scorer's way).
**Why:** cycle 20261022-174005-c1: v40 blocked by one spread-prone board; builder left idle in my earlier Next would waste 2+ cycles.
**How to apply:** at the PLAN right after such an approval. Related: [[review-lucky-bar-board-spread-rebar-question]], [[plan-futile-confirm-holds-slot-no-job-stop]].
