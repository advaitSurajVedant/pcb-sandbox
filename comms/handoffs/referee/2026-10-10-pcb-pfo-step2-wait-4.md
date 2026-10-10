task: pcb-pfo (score fr-keepout@v21 (f5d8428) under e5 against the v16 bar)   status: in progress, step 2 NOT started
  (the job has no exit code yet); the WINDOW LIST exists and is untouched
cycle: 20261010-040541-c1 (8 tool calls)
did:
- Release check: eval/VERSION e5, last RELEASES line e5 716d345. Go.
- One bare `tools/gpu-run --status e5-v21-20261010-024836` at 04:11:47: running, pid 730561, NO exit code, out.log
  empty (normal: it prints at the end).
- uptime 04:11:47: load average 1.11, 1.55, 3.08. No second load window since 03:32.
- bd note on pcb-pfo with the time and the uptime. Nothing else, as the bead and STATUS Next say for this case.
not done, on purpose:
- No v21 row, summary or results file was opened; nothing was published; no changed list; no verdict.
- No routing, no eval/ edit, no file written under runs/ or scoreboard/ (so no pcb-k9f, no pcb-n03 2c-2, no pcb-6wn).
- load_window.py --check was NOT run in this step: it stays the first act of step 2.
results: none (clock times only).
open:
- Job e5-v21-20261010-024836, launched 02:48:36: exit code expected 04:20 to 04:40. At 03:57, 7 dev-v2 boards and
  the 97 dev boards were left; this step did not look at the folders again.
- The cause of the load from 03:16 to 03:32 is still not found (the human is asked in STATUS Next).
playbook votes: none (no bullet of score-vs-multi-run-bar was used in this step).
files: comms/handoffs/referee/2026-10-10-pcb-pfo-step2-wait-4.md (this file). bd note on pcb-pfo.
commands that worked:
  tools/gpu-run --status e5-v21-20261010-024836                     (bare, once)
  uptime                                                            (bare)
next (step 2 of pcb-pfo, the first referee step in which the job has an exit code):
- Release check first (eval/VERSION; last line of eval/RELEASES), then bare
  `tools/gpu-run --status e5-v21-20261010-024836`, once. No exit code: open no row, bd note the time and uptime,
  end the step.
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
  bd note the job id, the board counts and the worst case in seconds. A dry-run problem for the window run: launch
  the -rr runs alone and bd note it. No decide() and no line_gain on first-run rows.
- Exit code not 0, a censored row, or fewer than 56 and 97 boards: say which, no verdict, bd note and stop.
