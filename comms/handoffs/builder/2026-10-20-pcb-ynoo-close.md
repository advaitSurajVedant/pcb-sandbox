# Handoff pcb-ynoo (builder, CLOSED, gate missed)

- Gate: main pass start 622 (needed below 613), pass 1 end 251 (needed 202 or less). Final opens 185 (v34 r1: 65). Informational.
- Done: `staged.net_tokens(dsn_text)` and `fixed_wiring(..., tokens=)` write each region wire's net exactly as the DSN network section does; used only by `--fr-regions`. After it, 241 of 241 fixed items match (scripts/fr_regions_netcheck.py). Tests green, new ~{ } case in tests/test_fr_regions.py.
- Lead's cause was mostly wrong: the old smoke had 15 unmatched of 241, not 179. Fixing it did not move the start (622 both times).
- Likely cause (not tested): the 68 routed nets' fixed wires still count as 622 unrouted items and block crossing nets. No second fix tried, per spec. The lead decides whether to park the line.
- Not done: the "expected start" sum (pads - 1) from the spec's part 1c. No LAUNCH.txt (the gate was missed).
- Run card: registry/runs/2026-10-20-builder-fr-regions-smoke3.json; output runs/builder/fr-regions-v1/smoke3.jsonl.
