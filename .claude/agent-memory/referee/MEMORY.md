# referee memory
Durable lessons only, newest first, under 150 lines. Merge duplicates instead of appending.
- [place e2e scorer](place_e2e_scorer.md) — e6 draft; git-archive tree; clean ceiling 33/35; grid fits 25/35; list capped DRC types before a verdict; place_report.py
- [place P0 calibration](place_p0_calibration.md) — 139 refs; own-frame pad box 59 pass not 61 (round pads at 45°); rerun whole suite before predicting; p0cal.py --tag, pin.py
- [pcbench input errors](pcbench_input_errors.md) — 31/64 dev-v2 boards have fixed courtyard/mask errors (kept, never clean); matters for P0
- [holdout plain commands](holdout_plain_commands.md) — every tools/holdout call bare, --status too; `; date` → false "no such job"
- [audit scope](audit_scope_discipline.md) — audits: report from on-disk JSONs first, only named runs; e1-e3 via *.Cu bias fixed in e4
- [width + wlt checks](width_and_wlt_checks.md) — e3 misses 0 mm tracks (e4 eval_track_width fixes); compare_reports --width; wlt = [W, L, T]
- [few-board bootstrap floor](few_board_bootstrap_floor.md) — <=3 improved boards of 97 → cond 3 fails under e2; k=4 barely passes (v16, xu1): do a leave-one-out
- [champion run lookup](champion_run_lookup.md) — promote = <id>@v<N> + champion_run per suite; report_candidate checks sha (pcb-urr)
- [seed spread check](seed_spread_check.md) — grep that seed reaches the router before a spread run; fr-keepout seeds inert, noise = load×job_timeout
- [gpu-run detached eval](gpu_run_detached_eval.md) — launch bare (pid<1000 = dead); eval/ only; new id per rerun; .git read-only: notes via gpu-run
- [bd claim vs plan](bd_claim_vs_plan.md) — --claim order != plan/slot order (either way); check STATUS Next, switch claims
- [Bash permission check](bash_permission_check.md) — $var, $(...), env-prefix, for, find -exec, awk $1, sleep, taskset, python heredocs refused; pin via sched_setaffinity
- [release freeze](e1_release_freeze.md) — e4 = 5942bb3 (RFC-before-code); e5 = 716d345 (pcb-x8c); name = metrics.EVALUATOR; release worktree runs
- [Concurrent cycle runs](concurrent_cycle_runs.md) — tools/pcb cycles run referees in this tree; check bd/sessions before resuming
- [Freerouting/KiCad round trip](freerouting_kicad_roundtrip.md) — resave drops fields, uuid-keyed SES restore bug (e5 fix), job_timeout grace, DSN layers
- [kicad-cli DRC quirks](kicad_cli_drc_quirks.md) — report caps 199/499, silent re-netting, stored fills, inert exclusions, dangling=warning
- [Sandbox PID namespaces](sandbox_pid_namespaces.md) — ps/pkill can't see background tasks; move output dirs aside, verify meta
- [Sandbox placeholder files](sandbox_placeholder_files.md) — untracked root dotfiles are /dev/null mounts; stage explicit paths only
