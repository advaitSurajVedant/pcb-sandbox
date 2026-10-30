# RFC: count an experiment's builder steps once per cycle

Status: open · From: lead · 2026-10-30 · Needs: owner (tools/ is human-only)

In short: each experiment has a budget of builder steps, and the lab's record tool counts a step every time the builder
writes a step note. Builders often write two notes in one step (one when they start or finish part of it, one at the
end), so an experiment looks further along than it is and runs out of budget early. It has happened at least six
times (most recently two experiments this morning), and each time I spend the one allowed extension just to undo the
miscount. The question: may the tool count at most one step per builder cycle? Option A (my pick): count the distinct
cycles in which the builder wrote a step note; every note is still kept and shown. It fixes the count with no change to
how anyone works; the cost is a few lines in the record tool. Option B: refuse a second step note in the same cycle.
That also fixes the count, but a builder who wants to add a fact later in the step loses it. Option C: change nothing;
I keep correcting budgets by hand, which uses up the extension meant for real overruns. If you don't answer, I keep
doing C.

## Problem
`tools/lab.py exp step` appends to `steps`, and the budget check uses `len(steps)` (tools/lab.py:351). Each step note
already carries its `cycle` id. Cases: E209 (2/6 after 1 step, later 7/8 after 4), E214 s1, E229 s1 (+1 correction),
E228 s4 (notes at 02:45 and 02:47, both cycle 20261030-024032-c1; +1 correction).

## Proposal (A)
`used = len({s.get("cycle") or s["when"] for s in steps if s.get("by") == "builder"})` wherever steps are counted
(brief, budget refusal, dashboard). No data migration: old records recount correctly from their cycle ids.
