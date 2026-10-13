---
name: plan-human-question-after-screen-pass-board-level-size
description: PLAN that puts a goal question to the human after a routed screen's PASS (routing below a design's default track width) and orders the reach count its consequence names; a one-script board-level size from stored run rows, a "only N boards" claim caught before it reached the spec, STATUS kept under 60 KB by moving the facts line to comms/plans/
metadata:
  type: feedback
---

PLAN c20261013-014100 (2026-10-13): [human] width question drafted, pcb-7a12 ordered, about $2.0, 17 calls.
Follows [[review-screen-pass-checks-with-control-and-half-run-witness]] and [[plan-wait-cycle-rule-width-key-from-router-input]].

**Rule 1: size the question from stored files before writing it, with the whole list, not a top-N print.** One look script over a published run
folder (rows.jsonl: T2 is `tiers.T2_legal_completion`, not `T2`; per board `placed.kicad_pro` gives board.design_settings.rules.min_track_width and
net_settings.classes) gave "Default width above the minimum on 28 of 35 boards, 14 incomplete, 5 with ratio >= 1.5". From the first print (top 6 by
open share) I had drafted "only two boards"; the full ratio list showed five. **Why:** the human decides from that sentence, and the builder's
control would have been set on a wrong number. **How to apply:** any "only N" in a spec or a [human] line needs the full sorted list printed first;
a number I give the builder as "must reproduce" is one I printed, not one I inferred.

**Rule 2: the fixed consequence's count comes before a task I had promised for "next cycle".** The screen's rule said "the count of where that width
binds is ordered then": pcb-7a12 went P0 and the page refresh (pcb-o457) moved back one builder step, with the reason in Next. Fix the count's word,
my expectation and both branches of the human's answer (yes + reach, yes + small, no or silence) before the data, in the spec and in Next.

**Rule 3: a [human] question that follows a trial names what we cannot see.** Beside gain and cost I wrote: the scorer already counts it legal (so
no rule of ours forbids it), the nets are signals by name (no supply rail), the designer's own routing is not visible to us, option 2 (neck-down
near the pin) is unchecked for the frozen router, and "no answer = nothing built". One question per line; carried no-answer items in a second line.

**Other facts**
- This shell refuses `$(...)` ("Contains shell syntax (string)") and heredocs ("file_redirect"): Write the script, change it with Edit, run it.
- dev-v2 run folders (runs/eval/fr-keepout@vNN-e7-*/dev-v2) hold no project file or DSN: rglob finds nothing; give the builder NOT MEASURED branches
  and point at the Referee's report for the run folder instead of guessing its name.
- A new Next line of 2.7 KB pushed STATUS.md to 61 KB: move the facts line verbatim to comms/plans/<date>-<topic>.md by script (split at the
  " CONSEQUENCES" marker so the fixed rules stay in STATUS), leave a short form. Carried rule lines: `{{KEEP:<prefix>}}` placeholders that apply.py
  fills from the old section (count == 1 asserted); time, job folders, exit_code files and load1 inserted by the script.
- `bd create ... --body-file <spec> --json` then rg '"id"|"title"'; `bd ready -l role:builder -n 3` confirms the order the builder will see.
