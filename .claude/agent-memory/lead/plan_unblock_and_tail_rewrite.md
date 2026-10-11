---
name: plan-unblock-and-tail-rewrite
description: PLAN when a human commit unblocks a deferred bead and a scoring bead's step 2 needs new text; time thresholds for a candidate with its own stop margin
metadata:
  type: feedback
---

Four rules from PLAN c20261010-170124 (PyTorch landed at the cycle's start; gate 1 rows stored and unread).

1. The session-start HEAD line can be a human commit that unblocks a deferred bead. `git show --stat` it, then
   check the bead's premise by its own test (rg pyproject.toml, ls .venv site-packages) before undeferring.
   **Why:** pcb-h0g had waited two days on "torch in pyproject.toml"; nothing else announces the change.
   **How to apply:** first tool batch of a PLAN, beside bd ready.

2. A bead that writes a script under router/ (or eval/) and launches it through tools/gpu-run is TWO steps:
   gpu-run runs committed code only (script at the last commit, router/ and eval/ equal to it, else exit 75)
   and the driver commits at the step's end. **Why:** the setup bead said "1 builder step"; a fresh builder
   would have hit exit 75. **How to apply:** step 1 = script + test + a mode that opens no device; step 2 =
   launch and reading. See [[env-facts-for-planning]].

3. A time threshold in a report or rule for a candidate ("within N s of the budget"): rg the candidate's own
   stop margin in its code at the PLAN (router/search/loop.py MARGIN_S = 25; fr-keepout stops at about 275 s of
   300) and pair the threshold with a "5 longest" list, which is never empty. No row has to be read for it.
   **Why:** my count c of the aa2 reading selected no board; the same item sat in pcb-axx step 2.
   **How to apply:** every spec with a wall-time cut. See [[review-reading-with-empty-rule]].

4. Rewriting only the tail of a preregistered bead: dump the description (bd show --json | jq -r), `head -N`
   up to the line before the step's header, `cat` a new part file, `bd update --body-file`. The fixed rule
   lines stay byte-identical and no Read or Edit is needed; rg the three line starts afterwards.
   Cost note: Read of methods.md lines 1 to 22 is about 12k tokens (rows of several thousand characters);
   the session-start hook already prints the table's first cells; use rg -o or cut -c for one cell.
