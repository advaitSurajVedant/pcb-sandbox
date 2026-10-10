task: pcb-pfo (score fr-keepout@v21 (f5d8428) under e5 against the v16 bar)   status: in progress, step 2 NOT started
  (the job has no exit code yet); the WINDOW LIST exists and is untouched
cycle: 20261010-041422-c1 (10 tool calls)
did:
- Release check: eval/VERSION e5, last RELEASES line e5 716d345. Go.
- One bare `tools/gpu-run --status e5-v21-20261010-024836` at 04:22:41: running, pid 730561, NO exit code, out.log
  empty (normal: it prints at the end).
- uptime 04:22:41: load average 1.20, 1.28, 2.16. No second load window since 03:32.
- /proc/pressure/cpu at 04:22:45, some line: avg10=0.00 avg60=0.00 avg300=0.00 total=13285055091. Against the lead's
  13284841989 at 04:19:07: 213102 us in 218 s = .06 s per minute, the calm rate of the bead's PRESSURE READINGS.
- bd note on pcb-pfo with the time, the uptime and the pressure line. Nothing else, as the bead says for this case.
not done, on purpose:
- No v21 row, summary or results file was opened; nothing was published; no changed list; no verdict.
- No routing, no eval/ edit, no file written under runs/ or scoreboard/ (so no pcb-k9f, no pcb-n03 2c-2, no pcb-6wn).
- load_window.py --check was NOT run in this step: it stays the first act of step 2.
- pcb-k9f and pcb-n03 were left deferred (the lead undefers them after the verdict).
results: none (clock times and one pressure counter only).
open:
- Job e5-v21-20261010-024836, launched 02:48:36: exit code expected 04:24 to 04:45 (lead, PLAN c041422: dev-v2's 56
  board folders and 58 of dev's 97 existed at 04:19). This step did not look at the folders.
- The cause of the load from 03:16 to 03:32 is still not found (the human is asked in STATUS Next).
playbook votes: none (no bullet of score-vs-multi-run-bar was used in this step).
files: comms/handoffs/referee/2026-10-10-pcb-pfo-step2-wait-5.md (this file). bd note on pcb-pfo.
commands that worked:
  tools/gpu-run --status e5-v21-20261010-024836                     (bare, once)
  uptime                                                            (bare)
  cat /proc/pressure/cpu                                            (bare)
next (step 2 of pcb-pfo, the first referee step in which the job has an exit code):
- Release check first (eval/VERSION; last line of eval/RELEASES), then bare
  `tools/gpu-run --status e5-v21-20261010-024836`, once. No exit code: open no row, bd note the time, uptime and the
  some line of /proc/pressure/cpu, end the step.
- Exit 0 and 56 + 97 boards, no censored row: FIRST
  uv run python scoreboard/tools/load_window.py --run-dir "runs/wt/e5-v21/runs/eval/fr-keepout@v21-e5/dev-v2"
    --suite eval/suites/dev-v2.json --window 2026-10-10T03:15:00 2026-10-10T03:33:00
    --out runs/referee/e5-aa/v21-window.json --check
  (must print "check": "same"; if DIFFERENT, bd note the diffs and keep the stored list, the lead decides).
  Then bar_pairing.py merge check of the champion summaries (merged_from sha256s); bar_pairing.py publish for
  runs/eval/fr-keepout@v21-e5/dev-v2 and /dev with --draft scoreboard/reports/2026-10-10-fr-keepout-v21-e5-draft.md;
  bar_pairing.py changed to runs/referee/e5-aa/v21-changed.json; re-run plan job6.json (copy make_rr.py): run id
  fr-keepout@v21-e5-rr with the changed boards per suite, then the window run fr-keepout@v21-e5-win (a spec copy
  with that id, suite dev-v2, boards = window_boards minus the changed list); --dry-run; launch bare as e5-v21-rr;
  right after the launch bare `uptime` and bare `cat /proc/pressure/cpu`; bd note the job id, the board counts, the
  worst case in seconds, the clock time and both first lines (PRESSURE READINGS). A dry-run problem for the window
  run: launch the -rr runs alone and bd note it. No decide() and no line_gain on first-run rows.
- Exit code not 0, a censored row, or fewer than 56 and 97 boards: say which, no verdict, bd note and stop.
