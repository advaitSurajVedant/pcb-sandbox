# Handoff: pcb-3efa [E121] closed (step 6 of 6)

- No-hint job e121-nohint-20261025-213957: bars met. Bus core with in-pad vias, then v40: 36 open vs plain v40 69;
  0 shorts, 0 KiCad DRC errors; via-cause failures 48 -> 4.
- Registered bus-vias-v1 (parent fr-keepout-v40, E121). Entry point router/bus_vias/__main__.py; candidate file
  router/candidates/bus-vias.json.
- Referee task already open: pcb-lu5t (one run on dev-v2-rs2; bar: no clean board lost, 120-channel 50 or fewer open).
- The 900 s dry run on the 120-channel board (scripts/e121_ver_dry.sh) died with its session and left no result.
  The small-board dry (NiMH-Charger) passed 45/45 in 10 s. The Referee run covers the big board.
- Nothing left for the builder on E121.
