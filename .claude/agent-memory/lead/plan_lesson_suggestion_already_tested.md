---
name: plan-lesson-suggestion-already-tested
description: A lesson's "only X could work" suggestion may already have been run as the next exp (E531 -> E532); exp similar on the exact X title before exp new (E549 dup)
metadata:
  type: feedback
---
When an old lesson says "only <X> could work" (E531: "only laying the whole array from one template"), the next
exp very likely already tried X (E532 ARRAY-CLASH 115/121). I opened E549 = E532 because my similar search used
other words and STATUS's Closed list named E531 but not E532.
**Why:** exp new only warns ("related (not refused)") and creates the exp anyway; a dup costs a stop and a lesson.
**How to apply:** before exp new, run exp similar with the lesson's own phrase for X, and add every follow-up exp
id to STATUS's Closed list when it ends. Related: [[plan-exp-new-created-despite-similar-print]].
