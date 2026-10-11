task: pcb-axx (joint-search-v1, gate 1 rows under e6), STEP 2 = the reading   status: DONE, bead CLOSED
cycle: 20261010-170124-c1 (about 40 tool calls, budget 35: one inline check was refused as a compound command and
went into a script file; the interim bd note was written at call 27, the final note before the close)

RESULT
GATE 1 VERDICT: PASS
e6 rows at cce1b7c, read while eval/VERSION = e7
counts as the gate 1 result under 6A or 6B once the release's name is in the tree; void under 6C (the job runs again)
- Status string as publish.status prints it from the main tree, both suites:
  informational (evaluator differs from eval/VERSION)
- This is the Referee's reading. The lead decides the gate at a REVIEW after the letter. No line_gain, no rule A,
  no hidden test (gate 1 has no bar; the line has no best yet).
- Report: scoreboard/reports/2026-10-10-joint-search-v1-e6.md and .json.

| suite | rows | T0 fails | T1 boards | error rows | mean T2 | T2 = 1 | clean |
| dev-v2 | 56 | 0 | 0 | 0 | .951597 | 36 | 18 |
| dev (dev-v1) | 97 | 0 | 0 | 0 | .998764 | 96 | 96 |
dev split: 7 real boards mean T2 .982871, 90 synthetic boards mean T2 1.0.

- RE-RUN RULE: selected no board (no T0 or T1 failure, no error row). No pinned tree was made, nothing was routed,
  runs/eval/joint-search@v1-e6-rr does not exist, "1 of 2" boards: none.
- Load list (cpu.json load above 6 at start or end), read before the rows: 6 dev-v2 boards, 0 dev boards, all
  class neither: nunchuk_rf_hw (1.19 -> 44.06), ponchoeduciaaiot (44.06 -> 52.61), prog-cc-100mA (52.61 -> 18.72),
  pwm-2420-lus (18.72 -> 20.02), rotorcontrol (20.02 -> 17.33), srambo_1 (17.33 -> 1.78). The bead's guess by
  folder times was 5 boards: kitspace_RPi_shield and kitspace_dropbot-front-panel (window 1) have load 1.38 to
  3.12 and are NOT on the list; nunchuk_rf_hw, ponchoeduciaaiot and prog-cc-100mA are on it and were not named.
- Time: wall_s of 265 s or more on 0 boards of either suite (longest 264.376 s, 4_digit_hex_display; dev longest
  255.73 s, LibreSolar bms-c1).
- Loop counters: dev-v2 final_is_state0 true on 51 of 56; sets_planned 0 on 33; NO sets_planned field on 15 (their
  state0_s is 212.1 to 264.3 s; the log has no reason field); a move tried on 8; a kept move on 5 (ThinkerShield,
  deskbot, flypi, mearm-base-pcb_ServoPCB, prog-cc-100mA). dev: final_is_state0 true on 97 of 97, no move tried,
  no sets_planned field on 1 (LibreSolar bms-c1).
- Table "no verdict, one run": 15 dev-v2 boards differ from the mean of v21's three e6 A/A rows, 8 above, 7 below.
  Below and on the load list: pwm-2420-lus (-.019, v21 spread 0) and srambo_1 (-.0126, v21 spread .0094). Of the 5
  kept-move boards, 3 are above v21's mean (flypi, ThinkerShield, deskbot) and 2 equal it (mearm ServoPCB,
  prog-cc-100mA). No cause is written for any difference.
- E0: 153 KiCad DRC JSON files in runs/eval/joint-search@v1-e6/e0/<suite>/<board>.drc.json, tier vectors in
  e0/index.json (17:13:18 to 17:13:28, CPUs 8-15,24-31, 8 at a time). This second DRC call of the stored boards
  counts 0 shorts and the row's T3 error count on 153 of 153.

CHECKS MADE
- Rows = manifest boards on both suites (same names, no board twice); stored routed file sha256 = the row's on
  153 of 153; every row says e6; both run metas: eval_commit cce1b7cd, canary gate 20 of 20, no subset.
- eval/drc.py and eval/metrics.py: `git diff --stat cce1b7c HEAD` is empty, so the E0 call from the main tree is
  the e6 code.
- git status: only the report pair is new under scoreboard/; nothing under eval/, router/ or registry/ changed.
- Machine at the report (17:15): load 0.29 0.37 0.85, CPU pressure some avg10 0.00.

NOT DONE / NOT CHECKED
- No board was routed or scored again: every T value is the job's stored row.
- The router commit is named by the job record and the launch-time byte check, not by the rows (step 1 handoff).
- 14 reports hit kicad-cli's cap per type (13 dev-v2, 1 dev; silk, footprint-library, text and solder-mask types,
  no short): T3 is a lower bound on those boards. Names and types are in the report JSON.
- runs/state/load.tsv was read for the job's window only as six lines copied into the report.
- scoreboard/evaluated.txt and champions.json were not touched: this run came from a bead, not from
  registry/pending.txt, and nothing is promoted.

FILES
- scoreboard/reports/2026-10-10-joint-search-v1-e6.md, .json
- runs/referee/joint-search-v1-e6/read_rows.py -> read.json; check_rows.py -> check.json; keep_e0.py;
  make_report.py (run in that order; each prints one summary)
- runs/eval/joint-search@v1-e6/e0/ (new folder beside dev-v2/ and dev/; board folders untouched)

NEXT
- Lead REVIEW: recount from the two results.jsonl; the gate is decided after the release-name letter.
- Referee, waiting for the letter: pcb-npg step 3, pcb-n03, pcb-k9f; pcb-eur wakes about 19:37.
