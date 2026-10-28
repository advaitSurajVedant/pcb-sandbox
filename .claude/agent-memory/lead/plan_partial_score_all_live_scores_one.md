---
name: plan-partial-score-all-live-scores-one
description: autopsy partial score = (done+live)/total = 1-dead/total, so a board whose opens are all free/via scores 1.0 and flips with cause class, not routing (E191 voo7) — not a training label as is
metadata:
  type: project
---

`tools/autopsy.py partial` score = (total - opens + live)/total = 1 - dead/total. An open with a free or via path counts
like a finished connection: a board with every open "live" scores 1.0; Own-Mailbox moved 0.97 → 0.67 with opens flat
(97 → 102) because causes flipped free/via → wires; decelerator4030 scored 1.0 with 654 opens on 195 connections
(routed board 1308 pads vs input 369; total from input, opens from routed).

**Why:** D009 asks for a partial-progress score as the training label; this one measures "no dead ends", not progress.
RFC part 2 (comms/rfc/2026-10-28-autopsy-board-clearance.md) proposes (done + 0.5·live)/total and a parts-match check.

**How to apply:** until the owner changes the tool, learning specs use open counts (or a weighted score computed in the
builder's own code) as labels, never the raw partial score; exclude boards whose routed pad count differs from the input.
Related: [[plan-per-board-run-label-noise-measure-first]].
