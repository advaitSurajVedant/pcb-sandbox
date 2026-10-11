---
name: plan-reopen-decided-by-overlay-measure
description: PLAN that had to decide "reopen the frozen router or open own-router" from a class table with no cause (SAME-RULES 842 of 923, NO SINGLE CLUSTER); decided "neither today" plus an opening rule fixed before the data, and a no-routing overlay measure (human path on the router's final board: FREE vs TAKEN) that splits the two lines' remits
metadata:
  type: feedback
---

When two lines could take a target and the table names no cause, decide what each line can and cannot close, fix
"class word X with reach >= the Gain rule's number opens line Y" before the data, and order the one measure that
separates them. That is a decision, not a third "READ, NOT DECIDED".

**Why:** PLAN c20261011-152454 (about $1.8, 17 calls). pcb-bouu: the pin leaves 842 dev-v2 connections open that the
human routed with the same rules; reach .037 against +.01; no cause. A residual router with no rip-up (own-router,
pcb-73y's deferred spec) closes only connections whose path is still free when the pin ends; rip-up moves
(joint-search, "a version without place moves is scored like a router version on the dev suite", program.md) are
for paths taken by router copper. So the split FREE / TAKEN is the opening rule. fr-keepout's two freeze conditions
did not move (boards outside the placement suite are not "placement-suite boards").

**How to apply:**
- `bd search` single words first: "leftover" found the deferred own-router bead (pcb-73y, a residual design with an
  old spec: dev-v1 paths, v16), "fallback" lessons name pcb-sw8s (the fallback's reach on leftover connections:
  REACH 3 of 42). "restart", "net order", "corridor", "blocked": nothing; joint-search-v1 (pcb-aji) is the only
  rip-up move tried (kept on 4 of 7 targets, informational).
- own-router's condition is in docs/PCB_END_TO_END.md section 5 line 4 and names place-v1 boards; opening it while
  joint-search is exploring is a departure (program.md lets me reorder only lines that have not started): name it at
  the PLAN that opens it.
- Overlay-measure spec parts that a fresh builder needs: item 0 per board (same pad coordinates; copper layers mapped
  by order, never by name: boards.tsv shows the human's inner layers as +5V, GNDREF against In1.Cu, In2.Cu; the bare
  final board lists the same open connections as the table), class precedence (NO-OVERLAY, NO-PATH, RULES, TAKEN,
  CROSS, STILL-OPEN, FREE), counts with and without the one board that holds half of the rows (Aleste, 475 of 842),
  a PARTIAL word below 12 of 18 boards, minute-60 rule, "do not write which line should open".
- Short path that worked: lead handoff "next" line, bd ready + in_progress, program.md lines 45-135 by Read with
  offset, ledger History head by rg -A8, then `bd create --body-file <spec under runs/lead/>` (takes a 5k spec with
  quotes and brackets; no shell quoting), one apply.py for STATUS (substring replace with count == 1, Next head by
  line prefix asserts) and the ledger (History insert, one cell replace).
