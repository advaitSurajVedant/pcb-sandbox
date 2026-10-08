# ADR-0003: test-set exclusions, detached suite runs, agent commit refs (accepted 2026-10-07)
Sources: comms/rfc/2026-10-07-test-set-exclusions.md (36fa8d1), 2026-10-07-detached-cpu-runner.md (b0126dd),
2026-10-07-driver-keep-agent-commits.md (a71581d), 2026-10-07-selftest-private-tmp.md (65cc2a3); all accepted.
- Data sources: program.md "Test-set exclusions" is the list agents must not fetch (now PCBWorld D3, PCBench).
  Boards from other sources stay allowed if licensed; leads also keep dataset/benchmark-collection repos out.
- Long suite runs (over 30 min) go through `tools/gpu-run` (CLAUDE.md). It starts only scripts under router/ or
  eval/ whose trees match the step's base commit, so code or manifests written in a step run detached from the
  next cycle on. Poll `tools/gpu-run --status <id>` in a later session; never wait inside a turn.
- tools/cycle.py keeps every agent commit as refs/agent/<cycle>/<step> before squashing. Hashes cited in
  eval/RELEASES, baselines or reports stay reachable; e1 release 9b30057 is reachable from
  refs/agent/20261007-154108-c1/referee.
- Self-test uses a private temp dir; shared runs/tmp/ scratch no longer breaks it.
