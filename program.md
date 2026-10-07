# program.md (human-owned: agents read it, never edit it)

## Goal contract
Tiers T0..T5, compared lexicographically, exactly as in docs/PCB_SANDBOX_AGENT_ARCHITECTURE.md §1.
Only DRC-legal copper counts as a completed connection. Changes to this section need you.

## Versions and conventions
- KiCad 9 or 10 through tools/kicad-cli (a system KiCad >= 9, or the KiCad 10 AppImage setup_pc.sh puts in
  ~/opt/kicad). Net syntax differs: (net 3 "GND") in 9 vs (net "GND") in 10; read both.
- Freerouting 2.4.x through tools/freerouting (bundled Java 25 runtime, headless), always with a time cap.
- Machine: Debian 12, AMD GPU (ROCm). PyTorch ROCm wheels at the learning milestone, not before.
- Units mm, KiCad board coordinates (y down). One ADR per convention in docs/decisions/.
- Default fab rule set for synthetic boards: 0.15 mm track width and clearance; vias 0.3 mm drill / 0.6 mm diameter.

## Budgets
- Per role run: turns lead 40, referee 60, builder 60 (tools/cycle.py); wall clock 90 min.
- Unattended cycles: 100 per day (read tools/token_report.py before raising it).
- GPU: one job at a time (PCB_MAX_GPU_JOBS) until a Trainer role exists.
- Pause everything: create a file named STOP in the repo root.

## Needs your approval
Evaluator releases (eval/VERSION), goal-contract changes, new tools, packages or network sources, data deletion,
anything under .claude/ or ops/, and every test-suite run.

## Test-set exclusions
- Do not fetch: PCBWorld D3, PCBench.

## Current milestone
M1: trustworthy evaluation (see STATUS.md).
