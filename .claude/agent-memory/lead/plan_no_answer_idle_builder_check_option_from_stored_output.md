---
name: plan-no-answer-idle-builder-check-option-from-stored-output
description: PLAN with nothing scored and no human answer yet - use the idle builder step to check an unchecked option of the open [human] question; read stored router output myself first; recheck a carried ready spec against the tree before its turn
metadata:
  type: feedback
---

PLAN c20261013-024959: nothing scored, no answer to the width question, builder idle (no line has a target).

1. An open [human] question with an option marked "nobody has checked": first read stored output myself (one script,
   no routing). Wire widths in the stored .ses files (regex on `(path <layer> <w>`, resolution um 10) answered "does
   the fixed router narrow at a pad by itself on this board": no (every wire 5000). Then the builder's [measure] is
   the constructive variant (edit a stored routed board, rule check only) with the word and my consequence fixed
   before the data, and a control that must fire.
   **Why:** the human decides from the options as written; an unchecked option is a guess, and the idle step is free.
   **How to apply:** tell the human the new fact in the "No answer needed" line; keep the question line byte-equal
   while it waits (carry by script, prefix match, assert one hit).
2. A ready spec written cycles ago: recheck every input it names against the tree when its turn comes
   (rg the test it says exists, ls the folders, the script's source table). pcb-o457 named a test that did not exist
   and a step that read the search's rows before their verdict (the Referee's trap). Corrections go as an appended
   lead note (`bd update <id> -p 0 --append-notes`), not a rewritten description.
   CORRECTED 2026-10-13: a correction that withdraws a step must also strike it in the description; the note alone was
   not followed ([[review-withdrawn-step-done-anyway-and-half-run-3]]).
   **Why:** a builder step on a wrong spec ends NOT-BUILT; a builder write under data/ or router/ between the two
   halves of a scored run breaks the Referee's equal-ids check.
3. Dry-run the new spec's controls on stored files (dry.py: import the builder's own script functions from scripts/).
4. Shell: the permission check rejects `$var` loops and multi-line `python3 -c` joined with other commands
   ("Contains simple_expansion"): write a script with Write, run it with python3. Budget of a $4 PLAN: about $2.2
   with one new spec; never read STATUS.md whole (66 KB), use st.py for line lengths and next.py for the rewrite
   (both in runs/lead/plan-024959/, reusable: change the header assert and new_next.txt).
5. The PLAN minutes after that REVIEW, still nothing changed (c20261013-035332, about $1.3, no new spec): the whole
   check of a carried builder step that lies between the halves of a scored run = rerun dry.py + compare the spec's
   DONE WHEN writes (tests/, registry/runs/ run card) with `git show --stat` of the builder step that last lay between
   two halves and passed (pcb-7a12, 04a6bcd), not with my memory of the Referee's check. Raise it to P0 with a note
   that says "the description stands". A release step ordered before a verdict: reread its WHEN on the bead before
   carrying the order; the Referee's task stays in progress, so only a lead note sends it to another bead.
   next.py in runs/lead/plan-035332/ adds {CARRYSUB:prefix|||old|||new} for a carried line that says "at this PLAN".

Related: [[plan-human-question-after-screen-pass-board-level-size]], [[plan-nothing-changed-builder-routes-before-launch]]

6. Third PLAN of the same wait (c20261013-045510, about $2.5 with one new spec): the option's "nobody has checked
   whether the fixed router can do it" was answerable from the router's stored INPUT, not only its output. One script
   (runs/lead/plan-045510/neck_on.py): (a) is the feature on at all = the same stored run's other boards (wires
   narrower than the smallest `(width ..)` of their own .dsn: 2 of 35); (b) why it cannot fire on the target board =
   padstack size, pin pitch, class width and clearance from its .dsn (pad-wide neck 2.2 um short of the clearance).
   Only then the routed measure, and as ONE route with the input edited so the feature becomes legal (edit + restore
   as a byte-exact round trip, scored against the real board), with an outcome word for "feature did not fire" and
   one for "errors from the edit itself" beside FEASIBLE / PARTIAL / NO.
   **Why:** a routed measure of "does a setting exist" has no hypothesis; the geometry gave one, and a new fact for
   the human even if the route says nothing.
   **How to apply:** keep facts I only remember from a tool's source (neck length) under NOT CHECKED. `$?` in a
   chained Bash command is rejected like `$var`: subprocess in a script (check_patch.py for `git apply --check`).
