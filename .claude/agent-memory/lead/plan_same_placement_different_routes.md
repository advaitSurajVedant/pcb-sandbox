---
name: plan-same-placement-different-routes
description: PLAN where a REVIEW left "why does the router stop on board X" for a builder measure; how stored logs answered half of it and shaped the spec
metadata:
  type: feedback
---

Before ordering a builder [measure] on "why does Freerouting stop on board X", read the stored routes of ONE placement
side by side myself; the question usually changes.

**Why:** PLAN c20261011-054241. The REVIEW's wording ("why Freerouting stops on RX5808 and 74Logic") would have sent
the builder to the wrong stage. Eight calls over stored files showed: RX5808 = Freerouting's result byte-equal across
routes, the router's fallback accepts the path in 2 of 5; 74Logic = one placement complete twice and cut at the job
timeout once. So the spec asked for the stage that differs and its reach, with fixed class words.

**How to apply:**
- Placement identity: placer.log `trials[].sha256` per setting and `returned`; the search's own routes live under
  `<board>/place/placed.ps-work/<setting>/` (router.log, fr-work/), the scorer's route beside routed.kicad_pcb.
- Freerouting's end: rg -o on fr-work/freerouting.log for "has not improved", "timeout:", "Auto-routing stage
  completed"; compare with router.log `job_timeout_s`. sha256sum of fr-work/board.ses across routes tells whether
  Freerouting or a later stage differs.
- Later stages: one jq with input_filename over the listed router.log files: fr_final, reroute.rounds, fallback
  (tried, routed_fail, batches[0].accepted, end_left_s). No `for f in` with a variable: the Bash tool refuses it.
- Rows: `.tiers.detail.unconnected_legal`; the -rr run holds the re-run's rows.
- A frozen line's reopen condition ("placement-suite boards fail for routing reasons") has to be read at that PLAN:
  write "read, not decided" in History and on the [human] line until the measure names the stage.
- STATUS: a Next with one more bullet than the old one makes 61 lines; join the [lead] text onto the referee bullet.
  A partial Read (offset/limit) is enough for an Edit of stale phrases in Risks.
- Related: [[plan-best-near-suite-ceiling]], [[review-open-connection-table]], [[plan-method-step-after-diagnosis]].
