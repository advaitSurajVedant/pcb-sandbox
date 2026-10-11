---
name: run-place-suite-waves
description: Run one column of the place-v1 table under scorer p1 (grid, placer or reference) in foreground waves of 4 boards, with the tree check, load record and time rule.
roles: [referee]
created: 2026-10-10
verified_by: [pcb-cld]
---
## When to use
- [run-place-suite-waves-1] (+0/-0) A task orders a place-v1 run that counts under p1 (A/A run, a placer version, the reference) with the pcb-k9f procedure: foreground only, waves of 4 boards, `--jobs 4 --cpus 0-7,16-23`. Not for dev-v2 / dev-v1 routing suites (score-candidate-release) and not for the publish (publish-noise-floor-and-bar).

## Steps
- [run-place-suite-waves-2] (+0/-0) Item 0, first call of every step: `date; uptime; git diff --stat c7abc45 HEAD -- eval/; git status --short eval/ router/; jq -r '.ids | join(",")' eval/suites/place-v1.json`. The diff must show the RELEASES line only and the status nothing; anything else: stop, bd note, route nothing.
- [run-place-suite-waves-3] (+0/-0) Write runs/referee/place-v1-p1-aa/step.json: `{"step": N, "item0": "YYYY-MM-DD HH:MM:SS"}` with item 0's date. The recorder (rec.py, same folder; runs/ is git-ignored, so it lives on this disk only) reads the time rule from it.
- [run-place-suite-waves-4] (+1/-0) One wave per Bash call, timeout 600000, never in the background. Wave N = ids[4(N-1):4N] of the suite file (9 waves, the last has 2): `uv run python runs/referee/place-v1-p1-aa/rec.py pre RUN N && uv run python -m eval.place_suite RUN --source grid --jobs 4 --cpus 0-7,16-23 --boards A,B,C,D && uv run python runs/referee/place-v1-p1-aa/rec.py post RUN N`. `pre` prints the wave's boards: compare them with what you typed.
- [run-place-suite-waves-5] (+1/-0) `pre` exit codes: 1 = the tree is not the p1 tree (route nothing), 4 = past minute 55 of the step (start no routing call), 3 = 1-minute load above 6: run `rec.py reading "<label>"` once, then the same wave with `pre RUN N go`, and mark that wave's boards in the report.
- [run-place-suite-waves-6] (+1/-0) After wave 9, in the same call: `... post RUN 9 && uv run python -m eval.place_suite RUN --source grid --jobs 4 --cpus 0-7,16-23 && uv run python runs/referee/place-v1-p1-aa/rec.py post RUN summary`. The call with no --boards must print `"scored_now": 0` and writes the whole-suite summary.json.
- [run-place-suite-waves-7] (+0/-0) For a placer version the place_suite part is the command of pcb-k9f's item 1 (`bd show pcb-k9f`; --source placer, --commit, --cmd); when RUN starts with "placement", rec.py also checks the registered command and that the archive tree the placer runs in (runs/eval/_trees/<commit>) has the commit's router/place files blob for blob. Run in pcb-cld step 2: 7 waves in 12 min.
- [run-place-suite-waves-8] (+0/-0) End of the step: `jq -rs` over runs/referee/place-v1-p1-aa/loads.jsonl for the load before each wave, into the bd note with runs done, waves cut and what is left.

## Verify
- [run-place-suite-waves-9] (+0/-0) Each `post` line: `"meta_scorer": "p1"`, `"missing": []`, `"tree_clean": true`, `"scorer_error": []`, `"not_p1": []`; `post RUN summary` shows `"rows_total": 34, "rows_distinct": 34` and `"scored_now": 0`.

## Pitfalls
- [run-place-suite-waves-10] (+0/-0) A grid run takes about 34 min, not the 18 of placement-v4: in most waves one board runs to about 260 s (74Logic, Amiga, Biscay, PSU-5V-6V, motor). Inside the 55-minute rule a step holds one grid run and about 6 waves of the next.
- [run-place-suite-waves-11] (+0/-0) A grid row with placer status failed and P0FAIL is a result (no grid fit: T2 0, a T0 failure), not a scorer error: 8 of 34 boards in pcb-cld. Only `scorer_error` rows are re-run (run id plus "-rr").
- [run-place-suite-waves-12] (+0/-0) The summary line place_suite prints after a wave covers that wave only (`"n": 4`); the run's numbers come from the call with no --boards.
- [run-place-suite-waves-14] (+0/-0) HEAD's placer can differ from the registered commit (the builder works on the next version in the same cycle): not a stop, because place_suite runs the placer from a git archive of --commit (eval.e2e.tree). `git diff <commit> HEAD -- router/place` is only a proxy and stopped a wave for nothing in pcb-cld step 2: write that diff into the note, stop on the archive check alone.
- [run-place-suite-waves-13] (+0/-0) ps cannot see other sessions from the sandbox: a load reading rests on /proc/loadavg, /proc/pressure/cpu and per-core busy shares from /proc/stat (rec.py reading), which say whether a burst is still on, not who caused it.
