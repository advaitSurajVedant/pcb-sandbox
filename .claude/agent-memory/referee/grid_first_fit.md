---
name: grid-first-fit
description: Grid floor first-fit rule (2026-10-10) - fit count 27/35 on place-v1, how to rerun the count and the before/after position check, and the two readings behind it
metadata:
  type: project
---

The grid floor (eval/grid_pack.py) uses first fit since 2026-10-10 (human's answer B to
comms/rfc/2026-10-09-grid-packing-no-fit.md): place-v1 fits 27 of 35 (strict rule 25), 26 of the 34 kept; P0 fails 0
among the fits. Supersedes the "grid fits 25/35" in [[place-e2e-scorer]].

**Why:** two readings are built in and are the human's to confirm in the place-v1 release request: the lead's (the
cursor stays where it was after a second-scan part) and mine (the second scan = the same scan from the top-left with
an empty cursor, rows PITCH_MM apart; "no position" = none on the two scans).

**How to apply:**
- Rerun the count: `uv run python runs/referee/p0/grid_fit_ff.py TAG OUT.jsonl [BASE.jsonl]` (writes OUT once; TAG
  "firstfit" adds P0 and pad_conflicts; BASE gives the boards whose spots differ). Under 1 s a board.
- Before any change to the packer's rule, run it once with the old code and keep the spots: a before/after position
  check needs them, and the older grid_fit_place-v1.jsonl holds no spots.
- The fixture alone cannot show first fit (its only part that fails the first scan fits nowhere). The canaries copy
  the fixture's keep-out as a band from y = 105 down (`_band_keepout` in eval/tests/test_grid_pack.py).
- Pinned pytest beside a job: `tools/q python3 runs/referee/pin.py uv run python -m pytest eval -q` (about 170 s;
  the log has dots and no summary line: count the dots). A `uv run python ...` inside a `;` chain is refused: run it
  as its own command ([[bash-permission-check]]).
