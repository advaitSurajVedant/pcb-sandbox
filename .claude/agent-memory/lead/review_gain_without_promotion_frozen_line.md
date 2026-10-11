---
name: review-gain-without-promotion-frozen-line
description: REVIEW where a parked (frozen) line's fix version gets line_gain YES and rule A inconclusive, beside a builder step that ended in an error - what the ledger takes, and the 2-script form (check.py + apply.py) that did it in 18 calls
metadata:
  type: feedback
---

At a gain with no promote on a parked line: the ledger takes the gain (counted steps +1 for the pending step,
gains +1, new W, since gain 0, best = the scored version by the Best rule), the status stays parked (Reopen needs
a trigger, a gain is none), champion, bar and the pinned inner router stay. Write once, plainly, "the line's best
and the champion differ from here on" and leave what follows to the PLAN. What is open goes under Risks as NOT
KNOWN (a repeated loss on a treated board; no single champion run put through rule A against its own 3-run bar),
never as how the inconclusive verdict "should be read". See [[review-registered-fix-version-and-bar]],
[[verdict-review-recipe]].

**Why:** fr-keepout-v22 under e7 (2026-10-11, pcb-fq8p): line_gain yes by rules 1 and 3, rule A inconclusive on
the clean share alone. The Referee asked "whether a frozen line takes a fix version without promote is yours":
program.md already answers (champion by promotion only, pin by a release), so the REVIEW decides nothing.

**How to apply:**
- check.py (Write, then `uv run python`): bar file `scoreboard/baselines/<line>-v<N>-e<M>-<suite>.json` has
  `.boards[]` with `T2`, `T2_spread`, `clean_runs`, `T2_by_run`; rows `.tiers.T2_legal_completion`,
  `.tiers.clean_pass`, `.tiers.detail.{unconnected_legal,deleted_copper,prune_rounds}`. One call recounts rule 1,
  rule 3, falls, clean losses. A switch's reach is in `.candidate_info.<its field>` per row (set on 6 of 56).
- Witness DRC: a row's `.tiers.routed` can point into a worktree (runs/wt/...); the same board is under
  `runs/eval/<run>/<suite>/<board>/s0/`. Copy .kicad_pcb + .kicad_pro, sha256 against the row, kicad-cli drc.
- apply.py: every ledger and STATUS edit in ONE script: `assert text.count(old) == 1` for each replacement, line
  swaps by index with startswith asserts, `assert lines <= 60`, write both files only at the end. Old strings come
  from the session-start STATUS print and from `sed -n 9p methods.md | tr '|' '\n' | cut -c1-1100`. A new Results
  or Risks line is paid for by joining wrapped continuation lines of an old Results entry. 2 calls instead of
  about 10 Edits and no Read of the long files.
- A builder step committed as "[builder][error] no summary": compare its commit time with the PLAN's (10 minutes),
  `ls -la --time-style=+%H:%M:%S` its run folder, write NOT MEASURED, add a bd note that lists what exists and what
  is missing. Do not run its test (pytest cache in the tree was an incident).
- Refused Bash forms this session: `<( )`, `${P%.ext}`, awk with substr or two awk programs in one command (use
  `cut -c1-100 FILE | nl -ba`), a variable holding a path with later expansion inside quotes.
