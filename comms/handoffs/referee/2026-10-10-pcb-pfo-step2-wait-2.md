task: pcb-pfo (score fr-keepout@v21 (f5d8428) under e5 against the v16 bar)   status: in progress, step 2 NOT started
  (the job has no exit code yet); wait task pcb-nig (dev-v2 loss breakdown) done and closed in this step
cycle: 20261010-031614-c1 (about 30 tool calls)
did:
- Release check: eval/VERSION e5, last RELEASES line e5 716d345. Go.
- One bare `tools/gpu-run --status e5-v21-20261010-024836` at 03:27:46: running, pid 730561, NO exit code, out.log
  empty. No v21 row was opened, nothing was published, no verdict. bd note on pcb-pfo with the time and the load.
- pcb-nig (stored rows only: no routing, no DRC, no gpu-run, no eval/ edit, no file under fr-keepout@v21-e5* or
  runs/wt/e5-v21* opened), closed:
  - scoreboard/tools/loss_breakdown.py: reads the 4 stored dev-v2 summaries (v16 aa1, aa2, aa3; plain Freerouting
    2.4.1 aa1), writes runs/referee/loss-breakdown/rows.jsonl (224 rows), the report and its json; one JSON line.
  - scoreboard/tests/test_loss_breakdown.py: 6 tests on made-up rows (classes sum to lost, the B split, the time-cap
    threshold, plain rows, a row without fr_unrouted, an evaluator error row).
  - scoreboard/reports/2026-10-10-dev-v2-loss-breakdown.md and .json. First line: "Diagnosis from stored rows; not a
    result, no verdict."
results (diagnosis, not scores; nothing here changes a verdict or a bar):
- Checks: sum of lost per champion run 1196 / 1209 / 1197 = the lead's values; classes sum to lost on every row.
- Champion v16, share of the lost connections, mean of 3 runs (range):
  A, Freerouting's first pass ended with them unrouted: 80.3% (79.5 to 80.7); with time cap 72.1% on 4 boards
  (Aleste, 120-channel, PSLab, karabas-nano), without 8.2%.
  B, lost although the first pass counted them routed: 19.7% (19.2 to 20.4); boards with router and evaluator
  deletions 18.0%, router only 1.6%, evaluator only 0, neither 0. Not split 0.1% (mppt-2420-hc has no fr_final).
- Aleste alone holds 56.1% of the lost connections, the top 10 boards 93.0%; 25 of 56 boards lose none in any run.
  Without Aleste: A 55.0% (time cap 36.4%, none 18.6%), B 44.8%.
- Plain Freerouting (ONE run, 55 boards: Horticulture is its evaluator error row, prune cap): 1478 lost against
  1195.7 for the champion mean on the same boards. Plain loses fewer than the champion mean on 7 boards, fewer than
  every champion run on 5: Aleste 666 against 673-675, 120-channel 112 against 121-126, PSLab 40 against 83-85,
  wavegen 13 against 22-23, 74Logic 0 against 3.
- The router's own last count (stitch.after) differs from the Referee's lost on 3 rows per run, by at most 2.
open:
- Job e5-v21-20261010-024836: exit code expected about 04:35, possibly later (see load). Until then the referee
  routes nothing (no pcb-k9f, no pcb-n03 2c-2).
- Load caveat for the v21 report, heavier than the bead's text: load average 28.97, 30.06, 16.86 at 03:27:46
  (0.42 at launch 02:48; 4.67 at 03:03:53; 2.03 at 03:08:20). About 28 runnable tasks beside a job that routes one
  board at a time on CPUs 0-7,16-23, for roughly the 10 minutes before 03:28 (5-minute average 30, 15-minute 17).
  Not identified by the referee (ps cannot see other roles' processes). The bead's caveat text names builder
  batches after 03:20 on CPUs 8-15,24-31 (pcb-x07 notes): if that is all of it, the job's CPUs were free, but 28
  tasks on 16 CPUs is not checked by me. If any of it ran on CPUs 0-7,16-23, v21's time-capped boards had less CPU
  than v16's bar runs. The rule texts are fixed and do not change; the report carries the caveat with the job
  record's load at start and end, and the lead decides what it means for the verdict's weight.
- loss_breakdown.py limits (report conclusion, line 5): no net or pad in a row, so A and B are counts by
  subtraction; a deletion count above 0 is on the board, not on the lost connection; fr_unrouted is Freerouting's
  count and lost is KiCad's; the champion's time_cap is an upper bound (reroute.remaining_s <= 77.0 s; the first
  pass's own duration is not stored; largest yes 72.5, smallest no 102.0); plain stores no router deletions.
- The tool's four input paths and the lead's check sums are typed in: a new champion needs them changed.
playbook votes: none (no bullet of score-vs-multi-run-bar was used in this step).
files: scoreboard/tools/loss_breakdown.py (new), scoreboard/tests/test_loss_breakdown.py (new),
  scoreboard/reports/2026-10-10-dev-v2-loss-breakdown.md and .json (new), runs/referee/loss-breakdown/rows.jsonl and
  summary.json, runs/referee/nig-bead.txt (the bead text, scratch),
  .claude/agent-memory/referee/loss_breakdown_fields.md (new), MEMORY.md (1 line)
commands that worked:
  tools/gpu-run --status e5-v21-20261010-024836                     (bare, once)
  uv run python scoreboard/tools/loss_breakdown.py                  (about 1 s)
  tools/q uv run pytest -q scoreboard/tests/                        (exit 0: 91 passed, 1 skipped; the skip is older)
dead ends: none.
next (step 2 of pcb-pfo, the first referee step in which the job has an exit code):
- Release check first (eval/VERSION; last line of eval/RELEASES), then bare
  `tools/gpu-run --status e5-v21-20261010-024836`, once. No exit code: open no row, bd note the time and uptime,
  end the step (pcb-nig is closed; no pcb-6wn work yet, it edits eval/).
- Exit 0 and 56 + 97 boards, no censored row: bar_pairing.py merge check of the champion summaries (merged_from
  sha256s); bar_pairing.py publish for runs/eval/fr-keepout@v21-e5/dev-v2 and /dev with --draft
  scoreboard/reports/2026-10-10-fr-keepout-v21-e5-draft.md; bar_pairing.py changed to
  runs/referee/e5-aa/v21-changed.json; re-run plan job6.json (copy make_rr.py; run id fr-keepout@v21-e5-rr, boards
  per suite), --dry-run, launch bare as e5-v21-rr. No decide() and no line_gain on first-run rows.
- Exit code not 0, a censored row, or fewer than 56 and 97 boards: say which, no verdict, bd note and stop.
