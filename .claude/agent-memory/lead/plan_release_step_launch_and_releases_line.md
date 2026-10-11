---
name: plan-release-step-launch-and-releases-line
description: PLAN of the release step that writes eval/RELEASES and launches the release's runs (e7 step 2, 2026-10-11); what tools/gpu-run refuses, why a rescore of stored boards is not a job, fixing a bar-composition rule before rows exist
metadata:
  type: feedback
---

Rule: before copying a Referee's "launch it as a tools/gpu-run job" into a spec, read gpu-run's own checks (its lines 77-87): the script must live under eval/ or router/ and exist at HEAD, and eval/ and router/ must have no uncommitted change (exit 65), one job per role (exit 75).

**Why:** PLAN c20261011-081650. The Referee's handoff planned scoreboard/tools/tiers_rescore.py as a gpu-run job (exit 64: wrong folder) and put the RELEASES edit and the launch in one step (exit 65 after the edit). Caught only because I read the launcher before writing the bead.

**How to apply:**
- A step that edits eval/RELEASES and launches: the launch comes BEFORE the edit, with a call number after which there is no launch, and "the lines are written anyway". Sound because publish.py labels a run by eval/ bytes against the release commit (BOOKKEEPING = VERSION, RELEASES) and aa_runs.py does not read RELEASES. See [[release-accept-version-bump]].
- tiers_rescore.py (4 at a time, fixed) records the last RELEASES line and eval/'s git status: run it after the RELEASES commit, in the foreground, one call per run and suite under 10 minutes; e0_backfill.py stops without the RELEASES line.
- A rule for composing a bar from fresh rows and rows scored again goes into the launching bead, "fixed here before any row exists", with the pairing by plan number.
- Suite at its ceiling and no measurable method step: a builder [measure] with no line on the pool boards outside the suite (runs/builder/pl, pcb-yf8's scripts), and say in STATUS that the exploring line's share was not recounted. See [[plan-best-near-suite-ceiling]].
- Cost: this PLAN spent $0.2 per call while I weighed launch orders at length; decide from the launcher's code first, then write.
