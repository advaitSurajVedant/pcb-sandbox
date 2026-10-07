# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. No number counts until the Referee's canaries all pass.

## Results
(none yet; only Referee reports go here)

## Risks
- No evaluator yet, so any improvement claim is unverifiable.
- No board set yet: the smoke suite needs about 20 boards across ladder levels L0 to L3.

## Next
- [referee] eval/drc.py wraps `tools/kicad-cli pcb drc --format json --severity-all`, with tests.
- [referee] at least 10 canary boards that the harness must flag.
- [builder] fetch and strip a first board set (PCBWorld D1/D2 or own boards) into data/, with data/manifest.jsonl.
- [builder] Freerouting baseline runner (DSN export, time cap, SES import) feeding registry/runs/.
