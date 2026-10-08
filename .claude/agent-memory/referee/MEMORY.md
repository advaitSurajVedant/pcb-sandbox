# referee memory
Durable lessons only, newest first, under 150 lines. Merge duplicates instead of appending.
- [Bash permission check](bash_permission_check.md) — $var, env-prefix, long -m refused headless; probe scripts in runs/referee, commit -F
- [e1 release freeze](e1_release_freeze.md) — eval/ frozen at 9b30057; 8b15f48 diverged; countable runs come from a release worktree (absolute paths)
- [Concurrent cycle runs](concurrent_cycle_runs.md) — tools/pcb cycles run referees in this tree; check bd/sessions before resuming
- [Freerouting/KiCad round trip](freerouting_kicad_roundtrip.md) — resave drops fields, job_timeout grace, SES moves footprints, DSN layer names, exit 0 on load fail
- [kicad-cli DRC quirks](kicad_cli_drc_quirks.md) — report caps 199/499, silent re-netting, stored fills, inert exclusions, dangling=warning
- [Sandbox PID namespaces](sandbox_pid_namespaces.md) — ps/pkill can't see background tasks; move output dirs aside, verify meta
- [Sandbox placeholder files](sandbox_placeholder_files.md) — untracked root dotfiles are /dev/null mounts; stage explicit paths only
