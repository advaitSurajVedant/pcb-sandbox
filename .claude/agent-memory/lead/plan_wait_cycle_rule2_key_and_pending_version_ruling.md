---
name: plan-wait-cycle-rule2-key-and-pending-version-ruling
description: PLAN beside a live hidden test with no builder task and a pending version - key stored rows by gain rule 2 (near-clean boards, same nets open in both runs); scoring bead whose item 0 is a ruling that routes nothing
metadata:
  type: feedback
---

In a wait cycle (hidden test live, every queued item is the Referee's), find the builder's no-routing task by a key the earlier measures did not use, and give a pending version its scoring bead with a no-routing item 0.

**Why:** PLAN c20261012-092809 (about $2 in all). Every earlier place-v2 measure summed worth by gain rule 1 (mean T2: .084 left, .029 at most on the placement side). Gain rule 2 (2 boards become clean) had never been read per connection. One look.py over the Referee's stored routed_drc.json of both placement-v4 runs gave 7 of 35 boards with 1 to 4 open connections, the same nets open in both runs on 6, and 3 boards with no other error: enough for a [measure] with words fixed before the data (pcb-6nsn). The pending placement-v6 got pcb-c1ii, whose item 0 is the Referee's RULING on standing rows (33 of 35 placements byte-identical), written before any score, with an ORDER block (hidden test answered AND the best's run 3 exists) instead of a bd dependency, so the ruling can run in the wait.

**How to apply:**
- Rows of a place run are runs/eval/<run>/place-v2/rows.jsonl (not results.jsonl); per board: placed/routed .kicad_pcb, p0_drc.json, routed_drc.json (unconnected_items carry net and pad text), router.log (one JSON record), fr-work/.
- In runs/lead/plan-034952/target.tsv stage_r1 is the REFERENCE route's stage (OTHER = not open there), not the candidate's; the candidate's stage is in runs/builder/pool-open-stage/table.tsv, and those are the builder's routes, not the Referee's runs (board lists differ).
- A human commit "request accepted: <rfc>" can be only the tool's status line: `git show --stat HEAD` first; no eval/ file = no new release fact.
- Bash refuses a heredoc holding braces with quotes ("expansion obfuscation") and one with `# ` lines ("Parser skipped input"): Write the .py and the checklist with the Write tool at once.
- Do not tell the Referee which ruling I prefer; put my expected verdict in STATUS, not in the spec. See [[plan-no-ready-builder-task-join-stored-tables]], [[plan-active-line-without-next-step-stage-clusters]], [[hidden-test-planning]].
