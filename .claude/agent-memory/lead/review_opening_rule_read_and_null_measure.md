---
name: review-opening-rule-read-and-null-measure
description: REVIEW where a builder overlay table reads a pre-fixed opening rule's branch and the Referee's null run of the promote comparison fails the champion itself; cheap witnesses and the reach splits I should have put in the rule
metadata:
  type: feedback
---

When a [measure] table decides a rule I fixed before the data, the REVIEW records which branch reads and leaves
the opening to the PLAN; my own splits of the reach go under Risks as limits, never as a second rule.

**Why:** 2026-10-11 (pcb-0rb6, pcb-7yts). The rule said "TAKEN cluster with reach >= .01 = joint-search's next
block". The word came out TAKEN (.02281), but my splits showed .00936 of it on boards the line's best
(fr-keepout-v22) already treats and only .00658 on rows with one blocking net. The rule was already fixed, so
these could only be written as limits. Beside it the Referee's null run showed rule A's condition 2 failing for
each of the champion's own 3 runs: a measurement, v22's verdict stands, the request to the human is the PLAN's.

**How to apply:**
- At the PLAN that fixes a reach rule on the pinned router's boards: define the reach WITHOUT the boards a later
  version of the line already closes (`ls runs/eval/<version>-rr/<suite>/` lists the treated boards) and ask for
  the split by the mechanism's size (blocker nets 1 / 2-3 / 4+) inside the rule, not after it.
- Recount: one check.py with csv.DictReader over the new table and the earlier one, Counter of the 5-field row
  key on both (multiset equality; duplicate keys exist: non-pad ends), class counts and boards per class with
  and without the dominant board, reach = sum(class rows / board connections) / 56.
- A spot check the builder left undone costs me 2 calls: wit.py with `sys.path.insert(0, ".")`,
  `from eval import drc, metrics`, `drc.run(copy, rules_from=Path(job["inp"]), severity_overrides=metrics.POLICY,
  return_report=True)["report"]` on a copy under runs/lead/; added items by net from worker.json `adds`, the
  row's `blocker_items` from rows.json; error-severity violations whose item uuids touch the row's added items.
- A bootstrap interval of eval.compare is witnessed without it: the bar file's `clean_by_run` (56 x 3), numpy
  percentile bootstrap with my own seed, 10000 resamples: all 6 lines agreed to 4 decimals. Control = the
  report JSON's first line against its `v22_published` block field by field, plus sha256 of the source files.
- Refused Bash forms this session: a `$J` variable holding a path reused across `;` parts; jq with
  `if .. then .. else .. end`; `ls -la X | cut -c24-; jq ...` chains. `echo ======` fails in zsh (use '-----').
  Passing: literal paths, plain jq arrays, one tool per call when a chain is refused.
- Token report: the lead is half the day's list price (about $2 a step); STATUS at 67 KB is printed at every
  session start. See [[review-ledger-surgery]] for the byte-offset cut.

Related: [[plan-reopen-decided-by-overlay-measure]], [[review-gain-without-promotion-frozen-line]].
