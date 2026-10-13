---
name: plan-wait-cycle-rule-width-key-from-router-input
description: PLAN beside a live scoring job with no builder task - a new key found by reading what the router is handed (DSN width and clearance against the project file's board minimum) and which part carries the open ends; reference boards hold no tracks
metadata:
  type: feedback
---

When every earlier key (mean T2, clean per connection, time, settings, rip move, human placement) has read null and the builder may not route, read the router's INPUT rules on the boards that carry the gap before saying "no builder task".

**Why:** PLAN c20261012-194433 (about $2.4 in all, $1.5 of it on six look scripts). The six place-v2 boards where the pin ends at its budget carry 60 % of the T2 gap and had been read only as "time-bound". Two cheap reads of stored files gave a target candidate: fr-work/board.dsn's `(width ...)` rule beside placed.kicad_pro's `board.design_settings.rules.min_track_width`, and a tally of the REF in each unconnected item's text ("Pad N [net] of REF on LAYER"). newer-motor: rule 0.5 mm, board minimum 0.2 mm, 43 of 49 open ends on U1. That became pcb-g8c6 ([measure], no routing) with word, expectation and consequence fixed before the data. The "power nets" key read null in the same pass (48 of 382).

**How to apply:**
- Per stored place-run board: placed.kicad_pro holds the net classes (net_settings.classes: track_width, clearance, via) and the board minimums; fr-work/board.dsn holds what the router really got (um). Compare the two before any time or placement story.
- data/boards/*/<id>/reference.kicad_pcb is the human PLACEMENT with the routing stripped (0 segments): the human's track widths are not there; make that an optional witness for the builder through data/README.md's fetch, never an input.
- dev-v2 run folders have another layout (results.jsonl, <board>/s0/...) and some hold only a few boards: give the spec a NOT MEASURED branch for that side instead of checking it myself.
- After writing "the other N boards have no room", re-read the class list: two boards had a wider power class. Correct it in STATUS, ledger, spec copy and a bead note by one script (count == 1 asserted per replace).
- This shell refuses awk's `$2` and `$(...)` ("Contains simple_expansion"): Write a look.py at once; bd create takes `--body-file`, bd update `--append-notes`.
- Referee in a wait: a note on the in-progress scoring bead with the three exit-code branches (missing = named no-routing bead, 0 = verdict, other = report). See [[plan-wait-cycle-rule2-key-and-pending-version-ruling]], [[plan-nothing-changed-builder-routes-before-launch]].
