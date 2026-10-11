---
name: review-registered-fix-version-and-bar
description: REVIEW of a cycle that registers a switch-gated fix version (pending, not scored) and publishes a multi-run bar - what I check, what I must not write about the pending verdict, and the 2-call STATUS rebuild
metadata:
  type: feedback
---

When a fix version is registered but not yet scored, the REVIEW states the expected gain against the rule's margin as a
risk and nothing about how a miss "should be read".

**Why:** REVIEW c20261011-050054 (fr-keepout-v22, my own departure from my trial rule). My first draft of the Risks line
said a verdict under +.01 "would say little about the mechanism and the PLAN should not read it as one". That
pre-excuses a Referee result that guards my own decision; I cut it and wrote "the rule, the bar and the re-run set were
fixed before the run and stay as written". The numbers that make the risk concrete: sum over the treated boards of
(builder's route T2 - stored 3-run mean) / suite size (+.0137 against +.01), the span of the bar's own run means
(.0027), and how many treated boards are on the Referee's noisy list (6 of 6).

**How to apply:**
- Checks that settled "off by default" in 3 calls ([[review-default-off-flags-and-new-floor]]): git diff of the frozen
  commit against HEAD on the router folder (every added line behind the switch), the test's two sides (a helper that
  copies route()'s lines and compares clamp with clamp is HEAD against HEAD again), the OFF route's DSN against the
  stored A/A one (path line only), and rg for who hard-codes the command and who reads the candidate file.
- A version-producing builder step counts at its Referee result: ledger steps column gets "(+1 pending: <bead>)".
- Bar recount: runs/lead/review-050054/check.py (run means, clean counts, dev-v1 as the mean of all 97, sha256 of the
  bar files against champions.json .suites[<suite>].champion_results_sha256; uv run python, not python3).
- trial.tsv keys boards without the "pcbench__" prefix and has side / arm / rep columns: print the header before
  keying on it (my C and G lookup came back empty).
- STATUS rebuild without reading it: runs/lead/review-050054/status.py (asserts on each line's start, swaps by index,
  merges two Now lines to free one for Results, writes STATUS.new), then cp. Two calls, 60 lines kept.
- A lead [decide] bead the Referee opens (pcb-gx06) goes into Next for the PLAN; the REVIEW does not decide it.
