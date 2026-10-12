---
name: review-two-step-block-word-settled-after-step1
description: REVIEW of step 1 of a two-step routed trial (rip moves from stored state 0) beside a Referee run stopped at a LOADED wave; the block word rule I wrote was settled after step 1
metadata:
  type: feedback
---

When a block has two steps and a block word, check at the PLAN whether step 2 can still change the consequence
after each possible step 1 word. In pcb-wwkg (joint-search block 3, 2026-10-12) I wrote "CLOSES only if both steps
read CLOSES; NO-CLOSE and CLOSES-SMALL share one consequence": step 1 read NO-CLOSE, so step 2 (25 min of routing,
one counted step) could no longer change anything.

**Why:** a step that cannot move the decision costs a builder step and a count toward the gate; I saw it only at
the REVIEW and had to hand the PLAN a "does step 2 still run" question.

**How to apply:**
- In a two-step spec write "step 2 runs only if step 1 reads <word>", or give step 2 content that can still change
  the consequence. Walk the word table once per step 1 word before `bd create`.
- A rip-move trial's records: `out.moves.jsonl` has per move `before`, `reroute.after` (raw, before the prune) and
  `after` (after value()'s prune), each (shorts, unconnected, errors). Compare raw against state 0 before accepting
  a cause sentence: here 0 of 68 raw re-routes had fewer open, so the word was not made by the prune; the builder's
  "inside the time Freerouting gets" was not in the records (moves took 8 to 56 s and ended by themselves).
- The loop stops when left < MOVE_MIN_S (90 s) + value estimate, however short the moves are: on 5 of 8 boards
  both runs stopped with sets untried (1 to 6 of 8 to 64). Sizing a trial by "135 s per move" at the PLAN missed
  this; count sets tried against planned per board and say "first sets only" where the loop stopped.
- A load rule for a run of N waves: size what one sample above the limit costs before the data (rule 1 cost a
  whole 39 min run, 35 boards, for one sample inside wave 2). The Referee's alternatives: a hold between waves,
  composing a run from not-LOADED waves. A change must be fixed before the next run's data.
- Bash forms refused again this session: `python3 - <<'EOF'` (file_redirect) and awk with a regex pattern plus
  printf on a file. Write the .py at once (see [[env-facts-for-planning]]); one apply.py with asserts did every
  STATUS, ledger and archive edit in one run ([[review-ledger-surgery]]).
- `git status` inside the sandbox shows about 18 untracked names (.bashrc, .claude/launch.json ...): character
  devices owned by nobody, the sandbox's own placeholders, not agent files.
