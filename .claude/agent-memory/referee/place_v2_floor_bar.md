---
name: place-v2-floor-bar
description: place-v2's noise floor and grid bar under e7 (pcb-o1sv, CLOSED 2026-10-12) — the numbers, the tool and its rules witness, what a verdict on place-v2 needs next, and the lessons of the publish step
metadata:
  type: project
---

place-v2's floor and grid bar are published under e7 with scorer p1 (pcb-o1sv, closed 2026-10-12 05:27), from the
stored rows of the 3 grid runs of [[place-v2-grid-runs]]; nothing was routed. Handoff:
comms/handoffs/referee/2026-10-12-pcb-o1sv.md.

**Numbers:** floor .005 (the rule's minimum: SE .001753, 2.5 x SE = .004383; from the run means .001476); bar mean
T2 .598462; noisy boards 12 of 35 (1 clean flip, bypass_crossmix); clean by run 3, 2, 2 (2 in every run); 10
no-fit boards, the same in each run, kept as rows with T2 0; marked waves none. Information only: SE over the 25
placed boards alone .002454 (2.5 x = .006135, above the minimum).

**Files:** scoreboard/noise/e7-place-v2.json (floor = `floors.champion_grid`), scoreboard/baselines/
grid-e7-place-v2.json, scoreboard/reports/2026-10-12-place-v2-e7-noise.{json,md}; tool
scoreboard/tools/noise_place_v2_e7.py (`--rules` once, then `--check`, then the write); test
scoreboard/tests/test_noise_place_v2_e7.py. champions.json and evaluated.txt untouched, as the place-v1 publish
left them (no place entry in champions.json; the bar lives in baselines/ only).

**Why:** place-v2 decides promotion of placement and search versions; with the floor and the bar a version can
get a line_gain verdict there.

**How to apply:**
- A verdict on place-v2: copy gain_place_e7.py for this suite (bar side = the baselines file, floor = the noise
  file's floors.champion_grid); the version needs its own Referee runs on place-v2 first. Open for the lead: the
  grid's floor holds no routing noise of the 10 no-fit boards, so which floor the Gain rules use against a
  version that places all 35 is the lead's to fix before the first verdict (I raised it in the handoff).
- A publish step from stored rows fits in about 30 calls and under 3 dollars: read the old tool once, write the
  new one as a private-copy twin with its own grid-only build(), `--rules; date; --check` in one call, then
  write + sha256sum + `--check` + second write + `sha256sum -c` in one call, then pytest.
- Rules witness that costs no extra call: the rules as a RULES list in the tool, `--rules` writes their sha256
  and the clock time once under runs/referee/<step>/ (never overwrites), build() stops when the file is absent or
  the text changed, and the report quotes time and hash. Say in the report what was already known of the rows.
- A check function must not crash on the case it is there to catch: r4() read rows by suite id and raised
  KeyError on a missing row; the made-up-runs test (one breaker per check) found it. Write that test with the
  tool, before the publish, when the budget allows.
- Read the .md once after the first write: a list printed where a number was meant, and a sentence of the old
  report was missing. The JSON files kept their bytes through the fix (sha256sum -c shows which file moved).
- The tool's R4 tree check runs on every build, so `--check` stops after the next eval/ release: that is the
  check speaking, not a changed file.
