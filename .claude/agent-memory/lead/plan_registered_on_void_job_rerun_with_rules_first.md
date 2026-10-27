---
name: plan-registered-on-void-job-rerun-with-rules-first
description: Builder registered a version whose only full test ran without board rules (E176 e176-v1); extend once for a 4-board rules rerun in the builder's slot before the Referee's dev-v2 run, and don't name a lever from "free" opens of a no-rules route
metadata:
  type: feedback
---
A version registered on a test job whose routes had no board rules (E176 e176-v1: log.json board_rules {}, v40 route 74Logic 227 open / wavegen 28 where the Referee's v40 is clean) has no real numbers yet. The Referee queue was ~6+ h (v41 runs, then v40 x3 under e14).

**Why:** a blind Referee dev-v2 run costs hours if the pick loses a clean board; and "free" opens on a route made with default rules (0.2 clearance) can be artifacts, since the autopsy uses the true, often tighter, rules.

**How to apply:** use the one budget extension for a rules rerun of the target + no-regression boards in the builder's own gpu slot (defer the task to when the slot frees, launch first, pair with the queued read). Pre-rule GO in the task. Tell the Referee task to read that handoff before building its job, and put the candidate's screen run in the same job as the yardstick's runs. Re-autopsy on the rules rerun before naming the next lever. See [[plan-harness-workdir-no-board-rules]].
