---
name: plan-human-answers-arrive-one-letter-twice-and-acceptance-side-effects
description: PLAN when the human's answers to a multi-letter question arrive and one letter has two different values (a general "as recommended" plus a later explicit letter), the request is accepted, and the acceptance closed beads; done under a 4 USD budget
metadata:
  type: feedback
---

When one letter of an answered question has two values, I neither pick silently nor stall: I order the work that is
the same under both readings, ask ONE [human] question, and name the default (the later, explicit answer) with the
point in time it takes effect.

**Why:** on 2026-10-13 (PLAN c20261013-140321) the track-width answers came as 9 lines: "As recommended: 1B, 2A, 3C,
4C" (reply to an old REVIEW note) and, the same minute, "1A" twice under the question itself; 2A, 3C, 4C agreed.
A release built on the wrong letter can cost the routing bill twice (about 25 hours), a question costs one line.

**How to apply:**
- See all answers in one call: `git diff <my last commit> HEAD -- STATUS.md | rg '^[+-]'` (answers arrive as commits
  "human: answer to the lead's note"; duplicates are double submits, the commit order is the answer order).
- Find what the open letter really changes from the request's proposal lines (here: the generator's file reads the
  same under 1A and 1B, only the scorer's limit differs, so a late switch is a scoring-again pass). Write that as MY
  READING, give it to the Referee as an item to confirm with file:line, and say "as far as I can tell" to the human.
- A runs rule fixed in an earlier PLAN fires by the agreed letter (4C): `bd update <id> -s deferred --append-notes`
  for every bead whose routes would run on replaced inputs, or the Referee's "in-progress task first" picks them up.
- An acceptance closes beads by itself (close reason "accepted"): besides my RFC task, a Referee [measure] the last
  Next still named (pcb-3oa2) was closed without its ruling. `bd show` each task of the old Next before planning on
  it; fold a lost question into the new task and say so.
- Rule on what the request's lead note left "for the PLAN after the answer" (passed gates stay passed; bests, floors
  and bars again within the new release; promotion needs its own hidden-test run on the new inputs).
- Builder beside a release in preparation: a no-routing class table of the router's own defect under BOTH letters,
  words and consequence fixed, so the fix version is ordered whatever the letter becomes.
- Answered [human] lines: an ANSWERED stub (what I did, what to expect) above the human's lines, copied verbatim by
  prefix match with asserted counts; a "[reply from the lead]" line under an answer to a note. The human's lines
  count toward Next's 15 (16 here: 8 mine + 8 theirs); older stubs go to the plan record verbatim.
- Budget: with 4 USD, reading Next whole (18 KB) plus a persisted-output detour cost 0.35 and made every later call
  0.2. First `rg -n '^## |^- \[human\]|answer from' STATUS.md | cut -c1-200`, then only the lines needed.
- Env: `for i in a b; do bd show $i` is refused ("Contains simple_expansion"): name each id. One apply.py (Next, a
  Now prefix on the REVIEW line, plan record with the old Next, ledger History line) = one call.
- 2nd use (PLAN c20261013-143923): a THIRD value for the open letter arrived (again "As recommended: 1B", stamped
  14:06) while my re-asked question was only committed at 14:11. Compare each answer's own stamp with the commit time
  of my question (`git log --format='%h %ad' -S'<question text>' -- STATUS.md`) before reading it as a reply to the
  re-ask. It was not one, but it was the newest word: I took it, withdrew the announced default (1A) openly in a
  [human] statement line ("No answer needed, unless you meant the other choice", the way back, the cost of a late
  switch), and did not ask a third time. An answer to an old note can also settle a side option I named only in a
  REVIEW ("4C, full" against a raise-only form): get the note's text with
  `git show <review commit>:STATUS.md | rg -o '<note prefix>.{0,2400}'`.
- Env (same PLAN, 1.9 USD in all): zsh refuses `git show $c:STATUS.md` and `echo =====`; write the hash to a file and
  use "$(cat file)". `bd create --body-file <spec>` takes the spec from a file. `git status` lists untracked dot files
  in the repository root (.bashrc, .gitconfig, .claude/commands): not mine, leave them and say so in the handoff.

Related: [[plan-human-answer-exposes-wrong-premise-in-my-question]], [[review-release-request]].

## Index line as it stood until 2026-10-14 (moved from MEMORY.md)
- [PLAN when the human answers arrive with one letter twice (1B, then 1A) and the acceptance closed beads](plan_human_answers_arrive_one_letter_twice_and_acceptance_side_effects.md) — 2nd use: a third value stamped before my re-ask; newest word taken, default withdrawn openly
