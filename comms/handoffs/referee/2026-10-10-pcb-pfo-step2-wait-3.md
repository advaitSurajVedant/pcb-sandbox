task: pcb-pfo (score fr-keepout@v21 (f5d8428) under e5 against the v16 bar)   status: in progress, step 2 NOT started
  (the job has no exit code yet); the WINDOW LIST of the LOAD WINDOW paragraph is made
cycle: 20261010-034313-c1 (about 20 tool calls)
did:
- Release check: eval/VERSION e5, last RELEASES line e5 716d345. Go.
- One bare `tools/gpu-run --status e5-v21-20261010-024836` at 03:55:28: running, pid 730561, NO exit code, out.log
  empty. uptime 03:55:28: load average 2.49, 2.27, 5.89. No v21 row, summary or results file was opened, nothing
  was published, no verdict. No routing, no eval/ edit.
- WINDOW LIST runs/referee/e5-aa/v21-window.json, made 03:57:26 while the job runs, from file times only:
  - scoreboard/tools/load_window.py (new): os.walk + lstat on the board folders, opens no file; the bead's rule
    (end = newest file in the folder, start = end of the board before, window = the interval overlaps
    03:15:00 to 03:33:00, ends inclusive); writes the list once and refuses to overwrite it; --check recomputes
    and compares (exit 1 if the window boards or their times differ).
  - scoreboard/tests/test_load_window.py (new): 4 tests on made-up folders with set file times.
results (clock times, not scores):
- 49 of 56 dev-v2 board folders existed at 03:57:26, 7 not started; the time order equals the manifest order.
- 19 window boards, consecutive in suite order: OpenHardwareExG_Shield (03:12:39 to 03:16:31), P8000_WDC_Emulator,
  PCB_serie_led_strip, RASPMINI, SynthDrumTrigger, ThinkerShield, Thremal-Printer, USBtin, badge2016, beast-phat,
  bypass_crossmix, cat-trainer, cobwebb-junction-box, deskbot, esp-leipa, f.60, hm-mod-rpi-rtc, karabas-nano,
  kitspace_120-channel-test-board (03:32:16 to 03:36:40). Full ids in the file's window_boards.
- The list is closed: boards that start after 03:33:00 exist, so the 7 boards still to come cannot enter it.
- Aleste (first file 02:58:18, end 03:02:36) and PSLab (03:41:43 to 03:45:56) are outside the window;
  karabas-nano and 120-channel, two of the four time-cap boards of the bar (pcb-nig), are inside.
open:
- Job e5-v21-20261010-024836: 7 dev-v2 boards and the 97 dev boards were left at 03:57; exit code expected
  04:20 to 04:40. Until then the referee routes nothing (no pcb-k9f, no pcb-n03 2c-2, no pcb-6wn).
- What the file times show about the rule, for the lead (it changes no flag here): a board folder's newest file is
  the candidate's end. The evaluator scores the board after that and writes nothing in the board folder, so by the
  bead's rule the scoring time of board N (1 to 62 s) lies in board N+1's interval. Flagging by each board's own
  first-to-last file gives the same 19 boards (differs_from_own_window is empty).
- Window run size: at most 19 boards, minus those in the changed list; worst case about 19 x 320 s = 1 h 41 min
  on top of the -rr runs.
- The load's cause is still not found; the referee cannot see other roles' processes from the sandbox.
playbook votes: none (no bullet of score-vs-multi-run-bar was used in this step).
files: scoreboard/tools/load_window.py (new), scoreboard/tests/test_load_window.py (new),
  runs/referee/e5-aa/v21-window.json (new), .claude/agent-memory/referee/load_window_file_times.md (new),
  MEMORY.md (1 line)
commands that worked:
  tools/gpu-run --status e5-v21-20261010-024836                     (bare, once)
  uv run python scoreboard/tools/load_window.py --run-dir "runs/wt/e5-v21/runs/eval/fr-keepout@v21-e5/dev-v2"
    --suite eval/suites/dev-v2.json --window 2026-10-10T03:15:00 2026-10-10T03:33:00
    --out runs/referee/e5-aa/v21-window.json --note "..."           (under 1 s; add --check from now on)
  tools/q uv run pytest -q scoreboard/tests/                        (exit 0; the one skip is older)
dead ends: folder mtimes (find -maxdepth 2) are not the end times: they show the last entry created, so the
  newest file has to be found below s0/.
next (step 2 of pcb-pfo, the first referee step in which the job has an exit code):
- Release check first (eval/VERSION; last line of eval/RELEASES), then bare
  `tools/gpu-run --status e5-v21-20261010-024836`, once. No exit code: open no row, bd note the time and uptime,
  end the step.
- Exit 0 and 56 + 97 boards, no censored row: FIRST load_window.py with --check (must print "check": "same";
  if DIFFERENT, bd note the diffs and keep the stored list, the lead decides). Then bar_pairing.py merge check of
  the champion summaries (merged_from sha256s); bar_pairing.py publish for runs/eval/fr-keepout@v21-e5/dev-v2 and
  /dev with --draft scoreboard/reports/2026-10-10-fr-keepout-v21-e5-draft.md; bar_pairing.py changed to
  runs/referee/e5-aa/v21-changed.json; re-run plan job6.json (copy make_rr.py): run id fr-keepout@v21-e5-rr with
  the changed boards per suite, then the window run fr-keepout@v21-e5-win (a spec copy with that id, suite dev-v2,
  boards = window_boards minus the changed list); --dry-run; launch bare as e5-v21-rr. A dry-run problem for the
  window run: launch the -rr runs alone and bd note it. No decide() and no line_gain on first-run rows.
- Exit code not 0, a censored row, or fewer than 56 and 97 boards: say which, no verdict, bd note and stop.
