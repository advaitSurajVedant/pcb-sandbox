---
name: plan-human-asks-scoring-feature-data-first
description: PLAN when a human message asks for something that only counts if the scoring changes (e.g. per-net wide traces): data task first (incl. a "router ignores existing rule" check), then one [human] question with numbers; a message mixing several asks = one task per ask, max 3
metadata:
  type: feedback
---
When the human asks for a feature that adds no clean board under the frozen scorer (2026-10-17: "routes need the
designer's wide traces / min widths"), don't build it and don't send a speculative RFC. First check what the rule
set already carries (input.rules.json "classes" / "class_width_rules": designer net classes already give power/ground
their widths), then a builder data task (no line, no routing): per net designer width vs class width vs our width,
split "class knows" vs "hand-drawn", a "router below class" bug check, an inputs-only predictor. After it closes, ask
ONE [human] question with its numbers (scoring change = their approval).
The same message's other asks: a concrete example in it ("5 parts on adjacent IC pins → place side by side") becomes
a NEW exploring line with a stored-data step 1 + park clause; a vague big build ("move-by-move neural model") gets a
plain reply: grow it from the pieces once one pays, "tell me if you want it now".
**Why:** c20261020-031346; cycles 10-17..10-20 all hit the usage limit, so splitting scarce steps needs cheap step-1s.
**How to apply:** a step cut by the usage limit that left files still counts as 1 builder step on its line; append-notes
the cut state (what exists, unwired) to the in_progress bead. See [[plan-human-redirect-start-queued-line-park-active]],
[[plan-human-reopen-new-approach-as-new-line]].
