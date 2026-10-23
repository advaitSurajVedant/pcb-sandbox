---
name: plan-probe-both-pre-and-post-route-forms
description: PLAN of a copper-adding fix (pours, zones) for one board → PART 1 checks it on the starter (pre-route) AND on the champion's stored routed boards of all runs (post-route); prefer post-route
metadata:
  type: feedback
---
When a fix adds copper (a pour or zone) to clean one board, PART 1 names two probe forms: (A) on the starter, before
routing; (B) on the champion's stored routed.kicad_pcb of every Referee run (r1, then r2-r3), as one more try in the
router's existing post-route stage. Park only if neither form joins all opens with 0 new errors. Prefer B in PART 2:
it leaves routing untouched on every other board, so the switch is inert by construction.

**Why:** pcb-jp64 (2026-10-23) checked only the starter; a pre-route whole-board pour may block Freerouting on that
layer, and v40's candidate.log showed a post-route "power-pour" stage already existed (tried 4, kept 0). pcb-r0xj
specced both forms.

**Outcome (pcb-r0xj s1):** A passed (5/5, 0 new), B found no corridor in routed copper (k=3 in r1-r3), so the
switch reserves the detour before routing = NOT inert elsewhere; REVIEW checks the fast loop's clean boards first.

**How to apply:** before speccing, tail the target board's stored candidate.log for an existing stage the fix can
join. Related: [[plan-lever-clause-names-probe-form]], [[plan-never-idle-pick-deterministic-board-untested-probe-form]].
