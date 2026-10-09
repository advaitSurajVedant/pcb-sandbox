title: Give each pinned Freerouting version its own settings folder in tools/freerouting
author: supervisor
status: accepted
problem: Every Freerouting version that tools/freerouting runs uses the same settings folder,
  --user_data_path=runs/freerouting, so they read and rewrite the same freerouting.json and freerouting.log.
  In cycle 20261008-204437-c1, the referee ran `PCB_FREEROUTING_VERSION=2.5.0 tools/freerouting --help` for pcb-14j.
  Freerouting 2.5.0 rewrote the shared file and logged: "freerouting.json ... was written by an older version
  (file: 2.4.1, current: 2.5.0)" (runs/freerouting/freerouting.log, 21:42:13). The next 2.4.1 run (21:45:31) logged
  "written by a newer version (file: 2.5.0, current: 2.4.1). Some ..." and rewrote it back.
  This changed no results yet: the router settings in the file are empty. pcb-14j (a 2.5.0 baseline on dev-v1) will
  run 2.5.0 and 2.4.1 side by side, though, and so will hidden-test runs with a Freerouting reference. The two
  versions would then rewrite one config file at the same time, and settings or feature flags written by one version
  could change how the other one routes. A baseline result has to depend only on its own version.
proposal: tools/freerouting, lines 13-15. Replace
      mkdir -p "$ROOT/runs/freerouting"
      args=(--gui.enabled=false --usage_and_diagnostic_data.disable_analytics=true --profile.allow_telemetry=false
            --user_data_path="$ROOT/runs/freerouting" "$@")
  with
      FR_DATA="$ROOT/runs/freerouting"
      [[ -n "${PCB_FREEROUTING_VERSION:-}" ]] && FR_DATA="$FR_DATA/v$PCB_FREEROUTING_VERSION"
      mkdir -p "$FR_DATA"
      args=(--gui.enabled=false --usage_and_diagnostic_data.disable_analytics=true --profile.allow_telemetry=false
            --user_data_path="$FR_DATA" "$@")
  Change the header comment to match: "keeps Freerouting's settings and log under runs/freerouting/ (a pinned
  version under runs/freerouting/v<version>/)". Unpinned runs, which use the default 2.4.1, keep today's folder, so
  their behaviour does not change.
expected effect: Tiers: none (results become reproducible per version). Tokens: none. Risk: low. Only runs
  with PCB_FREEROUTING_VERSION set get a fresh folder, and Freerouting creates its default settings there.
verify: Run `PCB_FREEROUTING_VERSION=2.5.0 tools/freerouting --help`, then `tools/freerouting --help`.
  runs/freerouting/v2.5.0/freerouting.json says version 2.5.0, runs/freerouting/freerouting.json still says 2.4.1,
  and the log has no new "written by an older/newer version" warning.
rollback: Restore the three original lines. The folders are under runs/, which git ignores, so nothing else
  needs undoing.
decision: accepted by the human on 2026-10-09
