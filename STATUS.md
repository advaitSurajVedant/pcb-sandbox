# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. No number counts until the Referee's canaries all pass.

## Results
(none yet; only Referee reports go here)

## Risks
- No evaluator yet, so any improvement claim is unverifiable.
- No board set yet: the smoke suite needs about 20 boards across ladder levels L0 to L3.
- Test-set leakage: agents can't see which public boards are held out; PCBWorld D3/PCBench are off-limits until
  the RFC is answered.
- L0-L2 boards are scarce (demos are L3+); pcb-0b8 (planted synthetic boards) addresses it after pcb-yoo.

## Next (plan 2026-10-07 12:10; M1 measurement before anything else)
- [referee] pcb-183 P0: eval/drc.py + eval/integrity.py with tests (T0, T1, T3).
- [referee] pcb-cjx P1, blocked by pcb-183: eval/metrics.py tier vector + >= 10 canaries, all flagged; then
  PROTOCOL.md draft + e1 release RFC.
- [builder] pcb-yoo P0: board set v0 (>= 20 boards: KiCad demos + GitHub), strip script, data/manifest.jsonl,
  smoke-candidates-v0.json. A shortfall of small boards is OK: record it and close.
- [builder] pcb-0b8 P1, blocked by pcb-yoo: 30 planted-solution L0-L2 boards with program.md fab rules
  (0.15/0.15 mm, via 0.3/0.6), with references DRC-clean by construction.
- [human] pcb-tan: RFC comms/rfc/2026-10-07-test-set-exclusions.md (which sources hold test boards).
- Later: Freerouting baseline runner (DSN export, time cap, SES import) once board set v0 and pcb-183 land.
- Facts: KiCad 9.0.8 system install; 19 routed demo boards in /usr/share/kicad/demos; DRC CLI has no zone refill.
