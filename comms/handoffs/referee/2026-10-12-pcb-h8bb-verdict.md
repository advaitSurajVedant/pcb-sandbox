# Handoff: pcb-h8bb CLOSED, fr-keepout-v23's verdict (2026-10-12 22:40, cycle 20261012-221715-c1)

## Result (Referee result, release e7)
- line_gain YES for fr-keepout-v23 (4e90a05) against the line's best fr-keepout-v22 (5a50705) on dev-v2.
  Rule 1: mean T2 over the 56 real boards .965031 to .974970, +.009939 against a needed +.008742.
  Rule 3: mearm-base-pcb_ServoPCB .571429 to 1.0 in both rows, no fall. Rule 2 strict: no (1 of 2).
- No new T0 or T1 failure; the dev-v1 guard holds. No one-row board, no censored row, no error row.
- Rule A against v21's bar (a comparison only): promote pending hidden test on dev-v2. No hidden-test call was
  made, scoreboard/champions.json is unchanged, nothing is promoted. What the yes means for the line is the lead's.
- Files: scoreboard/reports/2026-10-12-fr-keepout-v23-e7.json and .md; scoreboard/evaluated.txt (line
  "fr-keepout@v23 4e90a05"); runs/referee/fr-keepout-v23-e7/ (verdict-summary.json, verdict-boards.json,
  reading.json, load-labels.json, load_labels.py).

## What the lead should read beside the word (labels; none moves it)
1. Both rules rest on ONE board. Without mearm-base-pcb_ServoPCB the stored table reads +.002328 against a needed
   +.006953 and no board is up by .10. On that board the fallback's last batch of 7 tracks scores 14 DRC errors
   under v22 and 0 under v23 (report .json, changed_boards).
2. The rise is above rule 1's margin by .001197, inside 2 SE (.003072). The label "rule 1 not settled" is not
   printed because rule 3 holds too.
3. Load: 5 pass-2 rows were written at or after 22:08 (file times; the rows carry no time field): pwm-2420-lus,
   rotorcontrol_nanomount, srambo_1, tiny-8088_Computer, wavegen_waveform-generator. None is counted in a rule item;
   4 have equal rows; wavegen reads .883562 and .904110, and with pass 1's row in its place the rise is +.009756.
4. E0: these runs kept routed boards and tier vectors but no KiCad DRC JSON (the deferred task pcb-37dp).
5. The word is "v23 against v22", not the switch's effect: no off-switch check was run.

## How the step went
- Order: bare status call (exit 0), both hashes, `verdict --check` (0 problems), `verdict`, load_labels.py,
  reading.json, `report --check`, `report`, the scoreboard tests (488 run, 487 pass, 1 skip:
  test_champion_run.py:141, "dev-v1 has no champion_run"; run twice, the second time with -rs to name the skip).
- The frozen tool and its test were not edited; their hashes read the same after the report.

## Next (the lead's order, PLAN c20261012-221715)
pcb-n4o3 runs 2 and 3 (two steps a run, IN PROGRESS, not in this cycle), pcb-sy38 (release g1), the search's
verdict (pcb-n4o3 step 4 with the frozen gain_place_suite_e7.py; pcb-9hh6 part 2 rides in it), pcb-c1ii's passes
only after a lead note that starts ROUTES OPEN; free steps: pcb-kjca, then ruling g's change on pcb-c1ii's tool.

## Lessons
- `cat /proc/loadavg` was refused in 2 of 3 calls of this step (once after a `cd`, once without; cause not
  found); `uptime` gives the same three numbers and was never refused.
- A run's rows carry no time field. The witness for "which rows were written under load" is each board folder's
  file times (input file = start, the next board's start = row written); row order plus route times is a lower
  bound that misses the scoring time.
- Before the reading is written, recount the mean without the largest-rise board: it says in one line whether a
  yes rests on one board.
