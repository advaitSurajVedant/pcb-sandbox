# referee memory
Durable lessons only, newest first, under 150 lines. Merge duplicates instead of appending.
- [few-board bootstrap floor](few_board_bootstrap_floor.md) — <=3 improved boards of 97 → lo=0 → cond 3 fails under e2; ADR-0006 dominance fix unreleased (pcb-alb)
- [champion run lookup](champion_run_lookup.md) — promote = <id>@v<N> + champion_run per suite; report_candidate checks sha (pcb-urr)
- [seed spread check](seed_spread_check.md) — grep that seed reaches the router before a spread run; fr-keepout seeds inert, noise = load×job_timeout
- [gpu-run detached eval](gpu_run_detached_eval.md) — launch bare (pid<1000 = dead); eval/ only; new id per rerun; .git read-only: notes via gpu-run
- [bd claim vs plan](bd_claim_vs_plan.md) — --claim order != plan/slot order (either way); check STATUS Next, switch claims
- [Bash permission check](bash_permission_check.md) — $var, $(...), env-prefix, for, awk $1, sleep refused headless; scripts in runs/referee
- [release freeze](e1_release_freeze.md) — e2 = e31730f tree; master eval/ has unreleased ADR-0006 rule (pcb-alb); evaluator name = metrics.EVALUATOR; release worktree runs
- [Concurrent cycle runs](concurrent_cycle_runs.md) — tools/pcb cycles run referees in this tree; check bd/sessions before resuming
- [Freerouting/KiCad round trip](freerouting_kicad_roundtrip.md) — resave drops fields, random uuids for added props, job_timeout grace, SES moves fps, DSN layers
- [kicad-cli DRC quirks](kicad_cli_drc_quirks.md) — report caps 199/499, silent re-netting, stored fills, inert exclusions, dangling=warning
- [Sandbox PID namespaces](sandbox_pid_namespaces.md) — ps/pkill can't see background tasks; move output dirs aside, verify meta
- [Sandbox placeholder files](sandbox_placeholder_files.md) — untracked root dotfiles are /dev/null mounts; stage explicit paths only
