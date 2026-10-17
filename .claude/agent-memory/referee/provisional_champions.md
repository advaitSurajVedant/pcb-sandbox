---
name: provisional-champions
description: pcb-it1r — e9 champions block APPLIED (v34 + joint-search@v4 provisional, place-v2-rs pin = v34) and pin release pin34 (--pin-spec); state and NEXT as of 2026-10-16 17:28
metadata:
  type: project
---
Step A DONE (c20261016-170920): champions.json e9 block live (write_champions.py; backups champions.before*.json).
place-v2-rs inner_router = v34 pin {3d4a87c3, eval_commit ab2f80c, 300 s, seed 0, 6 switches}; ab2f80c chosen
because v34's dev-v2-rs runs imported 147094a's eval/ and the two differ only in eval/RELEASES.
Mechanism (lead's option b): eval/place_suite.py --pin-spec FILE (whole pin, exactly e2e.PIN_KEYS); defaults v21.
Tree rule: scoreboard/tools/e9_tree_rule.py PIN34 (4 files) → form "e9+h3+pin34"; test_p1_release re-pinned in place
(E9_READER_FILES place_suite.py + PIN34_FILES for the new test). Pin file runs/referee/pcb-it1r/pin_v34.json
(make_pin_spec.py --check). runs/ is gitignored: scripts live only on disk.
NEXT step B: RELEASES pin34 line naming step A's commit; one board first; re-score jobs grid / placement-v4 /
js-v4 / js-v5 (pcb-3wlk screen) with --pin-spec. Step C publish, informational, same-pin comparisons only.
**Why:** a new champions block breaks old tests that read the live file (frozen e7 tools); fix tests by
monkeypatching the tool's loader to an e7-block temp file, never the tool.
**How to apply:** any eval/ edit after a release = re-pin test_p1_release in place + a named form in the tree rule;
scoreboard tests need `uv run python -m pytest` (plain pytest can't import eval).
