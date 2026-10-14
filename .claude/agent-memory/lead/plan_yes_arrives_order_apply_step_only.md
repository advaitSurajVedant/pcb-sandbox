---
name: plan-yes-arrives-order-apply-step-only
description: PLAN when the human's long-awaited yes to an eval/ patch finally arrives (request accepted, eval/VERSION bumped by the acceptance, answers stamped several times); done in 9 calls, about 1.2 USD
metadata:
  type: feedback
---

After 68 waiting PLANs the yes came as one acceptance commit (eval/VERSION e7 -> e8, RFC status accepted) plus
answer lines under my [human] lines AND under the REVIEW paragraph in Now (the same yes four times; also 1B kept and
C for hidden boards). I ordered the apply step (S4a) only, on the Referee's in-progress bead (title + LEAD NOTE with
the human's words verbatim and my pre-check), and left the builder without a task until the successor tools exist.

**Why:** the release record (S4b) needs the apply step's commit hash, which the driver makes only at the step's end,
so the two can never share a step; the builder's next work (the pin candidate's runs, pending.txt) hangs on S6.

**How to apply:**
- Pre-check in my look script before ordering: `git diff --stat <runbook base> HEAD -- eval/` names only
  eval/VERSION, `git status --short eval/` empty, `git apply --check <patch>` exit 0, patch sha prefix.
- One apply.py (Write, then run): Now's version sentence corrected (the version file says e8 before e8 is in
  force: "no number counts until S4b"), an ANSWERED prefix on the stale REVIEW paragraph, old track-width Risks
  folded into one line, Next rebuilt with ONE ANSWERED stub over all of the human's answer lines (kept verbatim,
  asserted by count), bd update via subprocess (no shell quoting), record + handoff + checklist.
- STATUS went 66 -> 60 lines only by folding Risks and merging stubs: the human's answer lines count and are never
  removed by me.

Related: [[plan-human-answers-arrive-one-letter-twice-and-acceptance-side-effects]], [[release-accept-version-bump]].

## Index line as it stood until 2026-10-14 (moved from MEMORY.md)
- [PLAN when the long-awaited yes arrives (acceptance bumped eval/VERSION)](plan_yes_arrives_order_apply_step_only.md) — order the apply step only (record needs its commit hash); pre-check; one apply.py; ANSWERED stub over the human's lines
