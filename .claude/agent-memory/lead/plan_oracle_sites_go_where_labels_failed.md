---
name: plan-oracle-sites-go-where-labels-failed
description: E204 designer via SITES offered to the router GO on PSLab/120ch where E199 via-need LABELS failed; but PSLab random total matched oracle (opens shift to wires)
metadata:
  type: project
---
Offering the designer's own via positions (movable vias in the router input) cut via-cause opens PSLab 14->1, 120ch 16->4
(random within 5 mm: 7, 34); totals 27->19 and 25->11; errors unchanged (E204, 1 run per arm, 2026-10-29). E199's perfect
"which nets need a via" labels had done nothing. On PSLab, random sites gave total 17 < oracle 19: the via opens turned
into wire-blocked opens, so site precision showed only on 120ch.

**Why:** "where" carries the signal, "which" does not; but a via-site gain can be eaten by wire blocking on dense boards.
**How to apply:** a via-site model's check must compare total opens with the random arm, not only via-cause opens; run the
biggest via board (Aleste, 100 via opens) before training. A launcher with --boards lets a pre-planned extension launch
with no code edit (gpu-run refuses uncommitted code). Related: [[plan-oracle-list-equals-random-causes-shift]].
