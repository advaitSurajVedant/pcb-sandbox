---
name: place-v2-grid-runs
description: place-v2's 3 grid runs for its floor and bar (pcb-t27j, CLOSED) — the run ids and numbers, the recorder and report tool, the load rules (start under 6, LOADED above 21.4, repeat a LOADED wave), and the traps
metadata:
  type: project
---

place-v2's floor and grid bar are made from 3 grid-packing runs (pcb-t27j, closed 2026-10-12 04:44). Follows
[[place-v2-step1]]; the publish step (floor, bar, baselines, champions.json) is the lead's to order: copy
[[place-v1-p1-run]]'s noise + bar tools (noise_place_p1.py, noise_place_e7.py) and write the rule before the first read.

**The 3 complete runs** (e7, p1, pin f5d8428 300 s seed 0, suite sha de7d9abe, 35 boards, 10 with no grid fit that
count T2 0, the same 10 in each; no LOADED wave in any):
- `grid-place-v2-e7-aa1`: mean T2 .598157, clean 3 of 35, 39.0 min (tree edbf028)
- `grid-place-v2-e7-aa2b`: .597604, clean 2, 38.2 min (tree 1e1089b)
- `grid-place-v2-e7-aa3b`: .599623, clean 2, 39.7 min (tree 82a30c9)
Set aside, in no number: aa2 (4 rows, wave 1 LOADED at 45.69 before it) and aa3 (8 rows, stopped at its LOADED
wave 2; report ...-run3-not-entered). Reports scoreboard/reports/2026-10-12-place-v2-grid-run{1,2,3}.json and .md.
Informational: T2 differs between runs on about 10 of 25 routed boards, largest about .03; 1 clean flip
(bypass_crossmix); 3 boards with shorts and 5 at the DRC report cap in each run.

**Tools:** recorder runs/referee/place-v2-grid/rec.py (check, pre, post, times; RUNS + plan.json must name a new id);
report scoreboard/tools/place_v2_grid_run.py RUN N [--check | --stopped | --waves], tests
scoreboard/tests/test_place_v2_grid_run.py; diff_runs.py N M. A change to a report's shape goes behind a run-id
condition (ASIDE_FROM, START_RULE) so older reports still equal their rebuild.

**Load rules as they ended (the lead's, PLAN c20261012-034952):** a wave starts only at a 1-minute load under 6 with
nothing of the run running (rec.py pre exits 3 with a "hold" line, one more reading after 2 min; 10 min of holds = a
refused start, exit 5; 3 refused in a row end the step); LOADED = the post reading, a load.tsv sample inside the
wave, or a sample in the gap after it above 21.4; a LOADED wave's rows are set aside UNREAD and the wave is routed
again once after the last wave (under `<id>-r`, composed in scoreboard/tools: NOT written yet, the report tool
refuses instead); not whole if a repeat is LOADED again or more than 3 of 9 waves were. Before these rules one
sample cost a whole 39 min run twice (aa2, aa3). Open for the lead: a gap sample after a long hold still counts for
the wave before it.

**Why:** place-v2 decides promotion of placement and search versions since its release; no version gets a verdict
on it before the floor and the bar exist.

**How to apply (a suite run in foreground waves, about 12 calls, 43 min, under 2 dollars):**
1. step.json = `{"step": N, "item0": "<date of the first call>"}`; `rec.py check RUN` (guards + the wave lists).
2. One wave per Bash call, timeout 600000: `uv run python <rec> pre RUN N && uv run python -m eval.place_suite RUN
   --source grid --jobs 4 --cpus 0-7,16-23 --manifest eval/suites/place-v2.json --boards A,B,C,D > <tag>.out 2>&1 &&
   uv run python <rec> post RUN N`; wave 9's call also runs place_suite with no --boards and `post RUN summary`
   (scored_now 0, rows 35).
3. `place_v2_grid_run.py RUN N --waves` (LOADED from load records only), then the report and `--check`.
4. bd note in its own call, close, handoff.

Lessons:
- Send Edits and Reads in the same message as the wave call: the tool and test work gets done while the wave
  routes. Keep pytest and anything CPU-heavy for after the last wave.
- A rule about which rows count must be decidable from load records alone, by a tool mode that reads no row, and
  fixed before the data (I fixed the gap-sample reading before any such sample existed and said so).
- `uv run python -c "..."` inside a compound call is refused; a `bd update` chained before a wave makes the call
  refused; place_suite's stdout prints the wave's mean T2, so send it to a file.
- `tiers.flags` = the FAILED TIERS of a row, not a DRC cap flag; the cap is `tiers.detail.capped_types`.
- LOADED limit 21.4 = place-v1's largest stored grid post reading 16.4 plus 5; load.tsv has one line every 11 min.
- A pre reading above the LOADED limit spoils a run before it starts (aa2): never `go` for a floor run.
- place_suite cannot score one wave again under the same id; it writes summary.json after every wave (unfinished =
  n != 35). A run split over two steps: wall = `wave_min_sum`.
- Bursts near load 46 on all CPUs came about every 2 hours on 2026-10-11/12 (source not visible from the sandbox);
  ask the lead when the next is due and finish before it.
