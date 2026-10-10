task: pcb-pfo (score fr-keepout@v21 (f5d8428) under e5 against the v16 bar)   status: in progress, step 2 NOT started
  (the job has no exit code yet); side task pcb-j7g (set_champion.py) done and closed in this step
cycle: 20261010-025421-c1 (about 22 tool calls)
did:
- Release check: eval/VERSION e5, last RELEASES line e5 716d345. Go.
- One bare `tools/gpu-run --status e5-v21-20261010-024836` at 03:03:53: running, pid 730561, NO exit code, out.log
  empty (normal, it prints at the end). No v21 row was opened, nothing was published, no verdict. bd note on pcb-pfo.
- pcb-j7g (no routing, no gpu-run, no eval/ edit), closed:
  - scoreboard/tools/set_champion.py: sets one suite's champion in champions.json. Old champion fields (every key
    starting with "champion", plus decided_by, since, previous_champion) go under previous_champion; since = today;
    atomic write; one JSON line (old, new, rows_equal, written, review, warnings). rows_equal is
    report_candidate.baseline_rows (reused, not copied). It refuses: run or results missing (it never rebuilds), rows
    differ, results status != --evaluator, wrong suite_version or suite_sha256, other candidate id or spec version,
    spec at --router-commit not version N (git show), entry already set to the same champion, run and results.
  - scoreboard/tests/test_set_champion.py: 14 tests in a temp tree; each checks the live champions.json sha after.
    Replay of pcb-eci: git show 0df05d8:scoreboard/champions.json plus the pcb-eci args gives the smoke-v1 champion
    fields of 1a5b7ac, decided_by and top-level since aside, same key order.
  - playbooks/active/score-candidate-release.md: bullet score-candidate-release-25 (2 lines).
results (tests, not scores): `tools/q uv run pytest -q scoreboard/tests/` exit 0, 85 passed, 1 skipped (the skip is
  older: a suite without champion_run). pb.py lint score-candidate-release: ok. git diff scoreboard/champions.json: empty.
open:
- Job e5-v21-20261010-024836: exit code expected about 04:35. Until then the referee routes nothing (no pcb-k9f, no
  pcb-n03 2c-2).
- Load caveat for the v21 report (changes no rule): load average 4.67, 3.09, 2.05 at 03:03:53 and 2.03, 2.25, 1.95 at
  03:08:20; at launch it was 0.42. The job routes one board at a time, so something else used CPUs around 03:00
  (not checked what: ps cannot see other roles' processes from the sandbox). Step 2 reads the load at start and end
  from runs/referee/e5-aa/job5-record.json.
- set_champion.py, not covered: it writes a single-run entry (champion_run). A 3-run bar (champion_runs,
  champion_bar; dev-v2 and dev-v1 today) is written by the publish-noise-floor-and-bar procedure, not by this tool;
  run on such an entry it nests the bar keys with the old champion and lists noise and note under "review".
  Not tried on the live file (the bead forbids it); first live use should start with --dry-run.
- The replay test compares with the pinned commit 1a5b7ac, not with HEAD as the bead's text says: its smoke-v1
  entry equals HEAD's today (checked), and the pin keeps the test green after the next champion change.
- score-candidate-release.md is at pb.py lint's cap of 80 lines: the next bullet needs the lead to split or trim it.
playbook votes: none (no bullet of score-vs-multi-run-bar was used in this step).
files: scoreboard/tools/set_champion.py (new), scoreboard/tests/test_set_champion.py (new),
  playbooks/active/score-candidate-release.md (bullet 25),
  .claude/agent-memory/referee/playbook_line_cap.md (new), MEMORY.md (1 line)
commands that worked:
  tools/gpu-run --status e5-v21-20261010-024836                                   (bare, once)
  tools/q uv run pytest -q scoreboard/tests/
  uv run python scoreboard/tools/set_champion.py --file <temp copy> --suite-key smoke-v1 --candidate fr-keepout@v16 --router-commit 20c48ec --evaluator e3 --run runs/eval/fr-keepout@v16-e3/smoke/summary.json --results scoreboard/baselines/fr-keepout-v16-e3-smoke-v1.json --decided-by "<text>" --dry-run
  python3 tools/pb.py next-id score-candidate-release ; python3 tools/pb.py lint score-candidate-release
dead ends: a 9-line playbook bullet failed pb.py lint (file over 80 lines); details moved to the script docstring.
next (step 2 of pcb-pfo, the first referee step in which the job has an exit code):
- Release check first (eval/VERSION; last line of eval/RELEASES), then bare
  `tools/gpu-run --status e5-v21-20261010-024836`, once. No exit code: open no row, bd note the time, end the step.
- Exit 0 and 56 + 97 boards, no censored row: bar_pairing.py merge check of the champion summaries (merged_from
  sha256s); bar_pairing.py publish for runs/eval/fr-keepout@v21-e5/dev-v2 and /dev with --draft
  scoreboard/reports/2026-10-10-fr-keepout-v21-e5-draft.md; bar_pairing.py changed to
  runs/referee/e5-aa/v21-changed.json; re-run plan job6.json (copy make_rr.py; run id fr-keepout@v21-e5-rr, boards
  per suite), --dry-run, launch bare as e5-v21-rr. No decide() and no line_gain on first-run rows.
