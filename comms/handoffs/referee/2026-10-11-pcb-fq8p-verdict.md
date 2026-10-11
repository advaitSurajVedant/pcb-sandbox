task: pcb-fq8p [fr-keepout] Verdict of fr-keepout-v22 under e7 against v21's e7 bar     status: done (closed)
did:
- Copied the bead's RULE into the e7 draft (bar_pairing.py prereg: same hashes as the e6 draft, ecdf69dcb49f and
  3ea05a0d18e8), then wrote my reading rules R1 to R11 into the draft and hashed them (d9ccfb951e3c, 15:48:43)
  before any v22 tier was read. The tool refuses every later step if one of the three texts changes.
- Fall list from first rows only: empty. So nothing was routed and the second rows are the six treated boards' only.
- Verdict from the stored rows; report (md + json) published; evaluated.txt has the line fr-keepout@v22 5a50705.
results (Referee result, release e7, dev-v2 decides, dev-v1 guards):
- line_gain YES against fr-keepout@v21: rule 1 (dev-v2 mean T2 .9650 against .9512, +.0138, needed +.0100) and
  rule 3 (NRC2016, srambo_1, dropbot-front-panel, 120-channel up by .10 or more in both rows; no fall). Rule 2 no.
- rule A INCONCLUSIVE (no promote, no reject): dev-v2 fails condition 2 on the clean share alone (interval -.0536
  to 0); T2 interval +.0024 to +.0281; 13 won, 5 lost, 38 tied. The loss is 3 boards v21 had clean in some runs:
  cat-trainer (treated: 1 connection open in both v22 rows, 0 in v21's 3 runs) and the untreated deskbot and
  hm-mod-rpi-rtc (each at the value v21 had in 2 of 3 runs). dev-v1: all 97 boards tie.
- No new T0 or T1 failure, no error row, most prune rounds 9. Witness of the switch: 210 (264) in both runs.
- No hidden-test call, champions.json untouched, the pin stays v21.
files: scoreboard/tools/verdict_v22_e7.py (new), scoreboard/tests/test_verdict_v22_e7.py (new, 8 tests),
  scoreboard/reports/2026-10-11-fr-keepout-v22-e7.{md,json} and -draft.md, scoreboard/evaluated.txt (1 line);
  runs/referee/fr-keepout-v22-e7/{rules-hash.json, falls.json, window-dev-v2.json, verdict-summary.json,
  verdict-boards.json, verify.py, bead.json}
commands that worked:
  uv run python scoreboard/tools/bar_pairing.py prereg --bead-json <bd show json> --out <draft> --title "..."
  uv run python scoreboard/tools/verdict_v22_e7.py rules | falls [--check] | verdict [--check] | report
  uv run python runs/referee/fr-keepout-v22-e7/verify.py [--selftest]     (figures again without verdict_rerun.py)
  tools/q uv run pytest -q scoreboard/tests -rs                             (all pass, 1 known skip)
dead ends: a python heredoc in Bash is refused (brace with quote): use Edit. compare.group_rows returns tiers, not rows.
for the lead:
- A gain with no promote: by the Best rule v22 is the line's best (your ledger); the champion, the bar and the
  pinned inner router stay v21. Whether a frozen line takes a fix version without rule A's promote is yours.
- cat-trainer is the one treated board where v22 is worse, in both rows (inside the .03 threshold, so no fall).
- Two clauses of my reading rules were mine, not the bead's, and were not exercised: R4 (a fresh board that falls is
  re-run too) and R6 (a one-row board that loses a clean status v21 always had blocks rule 2). Overrule if you read
  them otherwise; the verdict does not depend on either.
not checked: see the report's "Not checked" (no v21 single run through decide(); deskbot and hm-mod DSN not compared;
  E0 DRC JSON of the re-scored rows not checked in this step).
budget: about 40 tool calls.
playbook votes: score-vs-multi-run-bar +1 (its order held; the fixed re-run set needed the new tool's `falls` step).
next:
- pcb-z8hh stays blocked on the human's letter (comms/rfc/2026-10-11-holdout-board-count.md). After a letter A:
  cmp tools/holdout with runs/referee/holdout-count/holdout.patched, guard, rehearsal, then the one launch.
