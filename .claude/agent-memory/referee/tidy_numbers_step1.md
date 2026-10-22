---
name: tidy-numbers-step1
description: pcb-932l tidiness release (10-22): step 1 pick + rulings, step 2 e12 STAGED (files, checks, pins, guard exception), what the bump needs
metadata:
  type: project
---
STEP 2 DONE 10-22 11:25 (cycle 20261022-104849-c1): e12 STAGED in the main tree, release RFC OPEN
comms/rfc/2026-10-22-e12-release.md; report scoreboard/reports/e12-stage-tidiness.md. Bead left in_progress for the bump.
- e12 content: eval/tidy.py (numbers = step 1 code byte for byte; SIDE, CHOSEN m5/m3/m6, BANDS, FLOORS per band,
  decide(), freeze CLI), eval/tidy_records/{dev-v2-rs2,place-v2-rs2}.json (by input layout sha256), metrics.py
  detail.tidy + EVALUATOR e12, run_suite/e2e DETAIL_KEYS "tidy", PROTOCOL §17, test_tidy.py, test_w1_cases E12_KEYS.
- Pins: runs/referee/pcb-932l/s2/pin_e12.py writes E12_FILES/E12_READER_FILES into test_p1_release.py (re-runnable).
  ANY eval/ edit before the bump = rerun it, then s2/after_fix.py (touched tests + only_e12_stage).
- Main tree now FAILS the e11 guard on purpose; e11_tree_rule.only_e12_stage = the narrow exception (tests use it).
  e11 runs (gain_e11 for v40 r2+r3) must read from a worktree at 88a24b80 or accept only_e12_stage.
- Checks: rescore_e12.py 182/182 identical (amendment: zone_refill.runtime_s is a timing echo); canaries.py; controls.py
  per band (all no, every band median 0.0); band_floors.py. report.py (step 1 md) is BROKEN vs new tidy_gain: don't rerun.
- Lesson: a float equality in a test (0.7-0.5 != 0.2) cost a 7-min full run; use abs(...) < 1e-12 from the start.
- AFTER BUMP: RELEASES e12 line, e12 tree guard + content file (copy e11_tree_rule shape), tidy_gain beside line_gain.

STEP 1 (08:43): report tidiness-numbers-e11.md; tools scoreboard/tools/tidy_numbers.py + tidy_gain.py; designers =
runs/referee/pcb-nc4l/designer_k9. LEAD RULED (REVIEW c20261022-082316-c1): m1, m4 one-sided; CHOSEN m5, m3, m6; per
size band; yes iff clean conditions on all boards AND >=2 chosen closer in some band AND no band worse on any chosen.
Builder used c=0.2 on every board (no input.rules.json in stored runs): say so when comparing builder vs scorer m5/m6.
v41 (via pass) recorded not screened.
