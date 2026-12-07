---
name: plan-gain-in-opens-not-clean-count
description: Before scaling a placement win, check each board's designer-placement opens; a board unclean on the designer's layout cannot add a clean board, pick boards where it is 0 (E591 → E593/E594)
metadata:
  type: project
---
E591 (12-07) cut bobc 26-29 → 8/17/10, a Referee gain, yet 21 of 35 clean could not move: the designer's own placement leaves 9 opens on bobc (ExG 11, 120-channel 14). The clean-count room was in five small boards (1-5 opens ours, 0 on designer placement; routes 12-420 s), only two of them with a P0-legal designer layout (clock_cb2, iCE40).

**Why:** the open-count gap (193 v 112) pointed at the three big boards for two days; the headline metric is clean boards, and the advisor had to point at the table's small rows.

**How to apply:** after a gain on one board, read runs/e580/out/table.md (ours v designer opens, P0_real in rows.jsonl) and rank boards by "designer 0, ours > 0" before choosing where the method goes next; judge by clean counts of 3 in one job, not medians, since 1-3 opens sit inside re-route noise. Related: [[plan-transfer-board-split-first]], [[plan-search-winner-is-designer-shape]].
