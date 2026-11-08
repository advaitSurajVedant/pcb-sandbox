---
name: plan-diag-where-then-unit-before-version
description: A diagnose that says WHERE copper blocks (E440 gap not layer) can still leave the fix unit open; check its blocker lists before speccing a per-item fix
metadata:
  type: feedback
---
When a diagnose names where our copper blocks (E440: 77 of 95 Aleste opens blocked by our trunk in another pad gap), read its per-row blocker lists before taking the builder's suggested fix ("pick the gap per trunk"). E440 rows listed 5-10 bus nets per open, so the unit may be the ribbon's room for crossings, not one trunk; opened E441 (blocker count 1/2/3+ x designer gap empty/taken) as a no-job diagnose while the cap was full.
**Why:** a per-item fix against a multi-blocker cause repeats E398-style trials without a split.
**How to apply:** done-when of the follow-up diagnose must discriminate the two units; also check overlap with scoring versions (E398/v65).
