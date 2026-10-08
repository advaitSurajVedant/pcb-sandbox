# referee memory
Durable lessons only, newest first, under 150 lines. Merge duplicates instead of appending.
- [seed spread check](seed_spread_check.md) — grep that seed reaches the router before a spread run; fr-keepout seeds inert, noise = load×job_timeout
- [gpu-run detached eval](gpu_run_detached_eval.md) — eval/ scripts only; reruns need new id; empty out.log normal; quarantine recovery via --skip-run
- [bd claim vs plan](bd_claim_vs_plan.md) — --claim order != plan/slot order (either way); check STATUS Next, switch claims
- [Bash permission check](bash_permission_check.md) — $var, $(...), env-prefix, for, awk $1, sleep refused headless; scripts in runs/referee
- [e1 release freeze](e1_release_freeze.md) — eval/ frozen at 9b30057; countable runs from a release worktree; playbook score-candidate-release
- [Concurrent cycle runs](concurrent_cycle_runs.md) — tools/pcb cycles run referees in this tree; check bd/sessions before resuming
- [Freerouting/KiCad round trip](freerouting_kicad_roundtrip.md) — resave drops fields, random uuids for added props, job_timeout grace, SES moves fps, DSN layers
- [kicad-cli DRC quirks](kicad_cli_drc_quirks.md) — report caps 199/499, silent re-netting, stored fills, inert exclusions, dangling=warning
- [Sandbox PID namespaces](sandbox_pid_namespaces.md) — ps/pkill can't see background tasks; move output dirs aside, verify meta
- [Sandbox placeholder files](sandbox_placeholder_files.md) — untracked root dotfiles are /dev/null mounts; stage explicit paths only
