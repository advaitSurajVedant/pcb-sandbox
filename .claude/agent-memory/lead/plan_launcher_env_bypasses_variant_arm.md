---
name: plan-launcher-env-bypasses-variant-arm
description: E365 route step void because the launcher's stored-plan env (PCB_E329 + E329_PLAN_DIR) returned before the variant lay ran; all arms got one plan
metadata:
  type: feedback
---
A variant arm read by one stage (E365_VAR in the lay) was silently bypassed: router/e369_e365_launch.py set PCB_E329=1 and E329_PLAN_DIR, so trunk_fix.plan_for loaded the stored plan and returned before any lay. default/best/worst were identical (karabas to the digit); Aleste 69/54/69 was pure spread. Cost: one step, then E365 stopped (11-05).

**Why:** I gated the read on numbers without asking the spec to prove each arm reached the stage that reads its env.

**How to apply:** For any arm-by-env spec, the done-when must include a per-arm log line from the stage that reads the arm's variable (e.g. "plan wires/hash differ per arm"), and a quick rg of early-return env paths (stored plans, caches) before launch. Identical arms to the digit = harness bug first. Related: [[plan-job-script-env-vs-spec]], [[plan-lay-arm-chain-inherits-designer-read]].
