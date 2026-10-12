---
name: review-registered-version-after-error-step-and-rule-two-readings
description: REVIEW of a builder version registered by my R-rule in a step the driver logged as "[error] no summary", beside a hidden-test launch; one R-rule had two readings and flipped on one silk warning
metadata:
  type: feedback
---

A builder step logged "[error] no summary" can hold complete work with only `bd close` missing (pcb-3cxy, placement-v6: handoff, run card, table and candidate file all written; `bd show <id> --json` read status in_progress, notes empty).
**Why:** the step hit its cap between the handoff and the close. Left open, the next builder step claims the bead and re-derives it.
**How to apply:** read the handoff and `git show --stat <commit>`, recount the rule myself, then `bd close <id> -r "<closed by the lead at REVIEW ...>"` from apply.py (the lead may close). In a spec, order "bd close, then handoff" and say to keep 5 calls for both.

My rule "no board has more DRC entries before routing, of any type" had two readings: total (PASS on 69 boards) and type by type (FAIL: clock_cb2 silk_over_copper 199 -> 200, a warning).
**Why:** the task text also asked for counts "by type"; I never ran the rule on stored rows. I took the total reading and wrote it as a departure, with the witness that no tier counts the type (routed row T3 0 and clean beside 393 such entries) and a withdraw option for the human.
**How to apply:** a DRC-count rule names its unit ("total" or "each type") and only the types the scorer counts; dry-run it at the PLAN on the previous version's stored rows (v5 against v4). At the REVIEW compute both readings before choosing. See [[review-patch-only-release-step-and-ambiguous-class-rule]].

Facts that cost calls:
- Stored place-run rows: `runs/eval/<run>/place-v2/rows.jsonl`, tiers under `.tiers.T1_shorts` / `.tiers.T2_legal_completion` (the builder's own `row.json` uses `T1`, `T2`). Two wrong guesses re-ran my placer section twice beside a live hidden test: put every stored-file read before the first process start in check.py.
- "<no net>" in a DRC item's description finds another part's netless segments, not board text on copper (NavigationThing read 0 that way): read R-rules by type (shorting_items, clearance) against `runs/referee/place-v2-release/drc/<board>/p0_reference.json`.
- "Switch off = old version": the builder's screen script already holds the placer command and the stored inputs (`<run>/place-v2/<board>/place/input.kicad_pcb`, `fixed.json`); sha256 against `placed.kicad_pcb` of both stored runs. Switch on: my bytes against the builder's placed board AND the board it routed (`route/<b>-r<k>/wd/placed.kicad_pcb`).
- A hidden-test candidate's code comes from the argument's commit (`eval/holdout_place.py` prepare_code -> `e2e.tree`, git archive), so a builder commit at HEAD between PLAN and launch does not enter the run.
- My launch spec's plumbing command lacked `--boards`: copy the plumbing line from the last launch handoff's "commands that worked".
- A heredoc with braces and quotes is refused ("Contains brace with quote character"): Write the script, then run it.
- What I run beside a live hidden test (placer, KiCad DRC, pytest) goes on the launch bead as a lead note with uptime readings, for the Referee's load line.

Cost: 21 calls, about $2.2. See [[plan-version-from-consequence-beside-hidden-launch]], [[review-default-off-flags-and-new-floor]].
