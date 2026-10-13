---
name: plan-wait-cycle-split-screen-and-stored-off-side
description: PLAN beside a live scoring job when the only ordered builder work is a routed screen; split it into a no-routing step and a gated route, and count the screen's OFF side over every stored route first
metadata:
  type: feedback
---

When the ordered builder step needs routing and a scoring job is live, issue ONE bead with two steps: step 1 now (script
with prepare / count / route sub-commands, the ON input copy, an input control against the stored router input, the count
control on stored files), step 2 behind a gate written in the bead (the job's exit_code exists AND no runs/jobs folder has a
pid without an exit_code). PLAN c20261012-201109, pcb-0cxr (riser width screen).

**Why:** the route must fit the one gap between two Referee jobs; a script that fails there costs four Referee steps of
waiting. And a made-up no-routing bead costs a builder step for nothing.

**How to apply:**
- Dry-run the gate at the PLAN: one Python line over runs/jobs/*/ (pid and no exit_code). Stale folders would block it
  forever; on 2026-10-12 only the live job was listed (1 of 51).
- Before fixing or issuing a "N of M closed" screen, count the OFF side myself over EVERY stored route of the board, other
  placements included (glob runs/eval/*<suite>*/<suite>/<board>/routed_drc.json): 0 of 37 closed in 7 routes meant no fresh
  OFF route and a threshold far from noise. See [[review-flag-on-off-trial-and-sentence-to-waiting-question]].
- Define "closed" per net, not by pad text: unconnected items on a net = its parts minus 1, and end names change when stubs
  appear. Strict count = sum of max(0, listed_n - open_n); print a loose count beside it. Add "board open count at most X"
  so a pass cannot be hollow; say which conditions were added at the PLAN, before any data.
- A width or class read from the router's input: open the project file's net_settings (classes AND netclass_patterns)
  before calling it a design fact or an export defect (the riser: 89 patterns all to Default 0.5 mm, class "wide" unused).
- A no-DRC upper bound that holds on nearly every board (52 of 56 dev-v2 inputs have a class above the minimum) decides
  nothing: order the DRC pass only on the branch that needs it (a pass).
- State what a full pass is worth against the gain rules in STATUS (+.0077 at 37 against the floor .005).
- The PLAN after it, job still live (c20261012-203724; about $1.7 of $4, 17 calls, no bead created): the gate opens by
  itself, so the builder's bead gets one note ("gate not met = at most 4 calls, no other task"). A gate that reads a
  keyword from my newest note (WAIT; a note that starts ROUTES OPEN) must not find it in a note written for something
  else: `rg -c` the note file for the keyword before bd update.
- The Referee's free step beside the job goes to the part of a LATER verdict step that needs no placer and no route (its
  two tools on made-up folders), before a report-correction bead: name the made-up cases with their expected words (my
  ruling's conditions become cases), tool 1 before tool 2, freeze by sha256, "sides as arguments" folds the P2 tool bead in.
- The STATUS cut is not a wait-PLAN filler: the probe (length map + marker regexp) showed the Results lines carry no cut
  marker, so every cut needs the line read. The lead's cost is output tokens: a shorter Next and notes written once as
  files (`bd update <id> --append-notes "$(cat file)"` takes any characters; check with rg -c on bd show).
- Tool facts: Bash refuses a heredoc holding Python ("Parser skipped input") and some `&&` chains with cut or awk: Write the
  script, then run it. `bd create ... --body-file <file> --json` takes the spec from a file. In jq, `{label, ...}` fails
  (label is a keyword): write `{label: .label}`.

**A second wait PLAN on the same live job (c20261012-210825; about $1.9 of $4, 22 calls, no bead created):**
- Before the Referee's free step goes to a later verdict's tools or to a report bead, check the NEXT verdict's own step
  list (the "next" items of its launch handoff) against `ls scoreboard/tools | rg verdict`: the tool of the verdict the
  live job feeds (build before any row is opened, test on made-up rows, rules step) was not built, and I had spent the
  previous free step on the tools of a verdict six steps away. Critical path first.
- The note = the launch handoff's items brought forward on the SAME bead: "no row, run folder or job record of the
  candidate opened", cases = the Referee's own + the item 0 text's edge readings + one per clause of my ruling, freeze
  by sha256, lettered points for me at this cycle's REVIEW. Read item 0 before writing an expected word: I had written
  "missing second row = exit not 0" against item 0's "cannot count in its favour" and caught it only on that read.
- The job's end from files, no row parsed: newline count and mtime of each results.jsonl of the run folders give the
  pass order and each pass's minutes (pass 1 72 min, guard 17 min: end 22:15, not the launch note's 22:07).
- The lead's own tally of a stored builder table (per board: class counts, end kinds) costs one script and belongs in
  FOR THE NEXT PLAN as a pointer, not in a made-up builder bead.
- Bash refuses a `for d in ...; do ... $d` loop ("simple_expansion") and `find -exec`: Write a look.py and run it alone.
  The Next section is replaced by an apply.py that copies unchanged lines by prefix (placeholders in next.md).
