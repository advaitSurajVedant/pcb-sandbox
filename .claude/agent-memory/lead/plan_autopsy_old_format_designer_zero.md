---
name: plan-autopsy-old-format-designer-zero
description: Autopsy reads designer tracks_mm 0 on old KiCad file-4 boards (P8000 has 9162 mm) — bundle score unreadable there; gate such boards by opens
metadata:
  type: project
---
The autopsy's designer_board.tracks_mm is 0 for P8000 (board_summary: "KiCad file 4", 9162 mm, 27 vias). So the 8.5 bundle score has no designer baseline on that board (found 2026-11-07, E403 PLAN).

**Why:** a bundle-score gate on such a board is unmeasurable by construction (like [[plan-trunk-blocked-tally-net-name-proxy]]).
**How to apply:** before gating a core exp on bundle score for a board, check designer_board.tracks_mm > 0 in its autopsy json; else gate on opens. tools/ is human-only: an RFC if it starts to matter.
