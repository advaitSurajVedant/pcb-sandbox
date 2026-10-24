---
name: plan-directive-carrier-stopped-next-part-runs-next-cycle
description: When a directive's only open experiment fails its pre-rule, start the directive's next part as a new exp the same PLAN and chain its first task p0 right after the in-flight launch
metadata:
  type: feedback
---
A directive's carrier experiment missed its bar (E080 layer split for D008, 10-24) -> exp stop it with the failing part's numbers, start the next part the directive names (E083 grouped vias) in the same PLAN, `directive read --exp <new>`, and make its first task p0 blocked-by the task running this cycle (cgbu launch), so it runs next cycle; the main bet's read goes blocked-by it (every other step holds), the learn card task last.
**Why:** the rule says a directive's first step runs this cycle or the next; with 3 ready tasks of the same priority the builder's pick is ambiguous.
**How to apply:** also: a learn exp whose route job plainly missed but still owes a model card (D010) -> force-close its "score if registered" task (`bd close --force`, it is blocked by the read), rewrite the read task as card + partial score, no registration. See [[plan-job-ended-rule-clear-lead-reads-and-stops]].
