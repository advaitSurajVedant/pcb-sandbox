# RFC: the autopsy should use the board's own clearance from its project file

status: approved, not applied yet

In short: the autopsy, the tool that gives each open connection one cause (a free path existed, it needs a via, other
nets' wires block it, or pads or the edge wall it in), checks paths with a 0.15 mm gap on newer boards. Those boards
keep their real gap (0.2 mm or more) in their project file, which the tool does not read. So it calls some
connections "free" that the board's own rules would block: the builder measured 4 such on Aleste, and on the P8000
board the "free" count drops from 8 to 5 under the board's value. We plan from these counts, so wrong counts send work
to the wrong place. The question: may the tool read the project file's gap? Option A (I pick this): read the default
and per-class clearance from the project file (.kicad_pro, net_settings) and the board's rule file (.kicad_dru) when
they are next to the board, and only fall back to 0.15 mm when neither has one; it costs a small change and a re-run of
the autopsy on the scored boards (minutes). Option B: leave it; we then correct the counts by hand in each plan, which
is slow and easy to forget. If you don't answer, the counts stay as they are and the lead notes the overcount in plans.

## Problem
`tools/autopsy.py board_rules()` (lines 518-555) takes the clearance from a rules JSON if given, else from net classes
written in the board text (KiCad 5 only), else `PCB_AUTOPSY_CLEARANCE` or 0.15 mm. KiCad 6+ boards keep net classes in
`<board>.kicad_pro` (`net_settings.classes[].clearance`) and extra rules in `.kicad_dru`, so they get 0.15.
Evidence: E188 (runs/e188/summary.json, `autopsy_classes.clearance`): Aleste free 22 -> 18 with the netclass 0.2 mm;
P8000 (0.254) free 8 -> 5; ExG (0.203) unchanged.

## Proposed change
In `board_rules()`, before the 0.15 default: if `input_path.with_suffix('.kicad_pro')` exists, take the Default
class clearance (and per-net class clearances if the grid supports them; else the largest class clearance used by a
routed net); if a `.kicad_dru` has a `(constraint clearance (min ...))`, take the larger. Record `source`.
Test: Aleste, P8000, ExG autopsy free counts match E188's clearance column.

## Cost and risk
Free counts on the scored boards drop a little; older autopsy records are not comparable on "free" without a re-run.

## Second question (added 2026-10-28 08:50 UTC): the partial score
In short: you asked that a half-finished board score partially well, so the training can learn from it. The partial
score the same tool gives today counts a connection that is still open but has a free path or a via path exactly like
a finished one. So a board where every open connection could still be routed scores 1.0, the same as a finished
board, and the score drops only when the cause of an open changes, not when more connections are routed. The builder
saw both this week: one training board scored 0.97 then 0.67 with the same number of open connections (97 and 102),
and another scored 1.0 with 654 open connections, because the routed board had more parts than the input and the tool
counted opens on one and the total on the other. The question: may the tool change? Option A (I pick this): finished
connections count 1, open ones with a free or via path count one half, the rest 0; and the tool refuses a board whose
parts don't match the input (it reports "parts differ" instead of a score). It costs a small change and old partial
scores are no longer comparable. Option B: leave it; the next training then uses open counts, not the partial score.
If you don't answer, the training uses open counts and the partial score is not used as a label.

Detail: `tools/autopsy.py` line 1401, `score = (total - len(opens) + live) / total` = 1 - dead/total. Proposed:
`(done + 0.5*live) / total`, and `total`, `opens` both from the routed board's pads after checking its footprint set
equals the input's (decelerator4030: 1308 pads routed vs 369 input; E191 step 1, comms/handoffs/builder/2026-10-28-pcb-voo7.md).
decision: approved by the human on 2026-10-28; pcb could not apply it yet (Claude changed nothing: t offers options and no answer picks one. Saying "A for both" (or one letter per question) is enough for me to make the change.  `git status` shows untracked files, such as `.bashr). It waits on the dashboard, where the human can try again; if this way cannot work, propose another.

evidence 2026-10-31 (lead, from E265, builder informational, runs/builder/e265/s1.md): the same gap problem makes the diagnosis report paths that are not legal. Of 45 open connections it marked "a path existed" or "needs a via that fits", our own search re-run at the gap the diagnosis uses found 30 paths, and KiCad rejected 29 of them (clearance 268 errors, solder mask bridge 189). At the board's real rule only 6 of 45 were legal. Applying option A would move most of these from "free" or "via" to "wires" or "walled" and stop sending work at them.

evidence 2026-11-07 (lead, from E434 and E435, builder informational, runs/builder/e434/finisher.md): it cost us three
more experiments today. The diagnosis says 21 of Aleste's 33 failed connections "need a layer change that fits" on the
champion's finished board. Our repair step tried every one and found no path; a replay on a grid five times finer
(only 6 of the 21 could be matched by name, 5 ran) found none either. The grid is not the cause; the 10-31 evidence
above (KiCad rejected 29 of 30 such paths) is the likely one.
In short, for the owner: this change was approved on 10-28 but never applied, because the helper who edits the shared
tools waited for a reply naming the option. The question: may it apply option A (read the board's real gap from its
project files) for both questions in this request? Replying "A for both" is enough. If yes, the failure counts we
plan from stop sending work at connections that can't legally be routed (Aleste's "needs a layer change" count would
drop, we expect, to a few). It costs a small change to the tool and one re-run of the diagnosis. If you don't answer,
we keep discounting those counts by hand, as we did today.
