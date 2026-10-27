---
name: plan-board-rules-field-not-a-rules-test
description: log.json board_rules is always {} for v40 (old v48 --board-rules DSN switch); test rules by rules-in/ files + minima.min_clearance vs the board's .kicad_pro
metadata:
  type: feedback
---
log.json "board_rules" is NOT the sign a run used the board's design rules. It is the old v48 `--board-rules` DSN switch
(router/fr_keepout/rules.py returns {} when not ENABLED); v40 never sets it, so it reads {} on healthy runs too.
Two of my specs (pcb-cesd step B, pcb-hxt1 launch check, 10-27) said "stop if board_rules is empty": both would have
stopped healthy jobs (e176r wavegen: board_rules {}, minima.min_clearance 0.15 = its .kicad_pro 0.15, rules-in/ full).

**Why:** I wrote the earlier void ruling ([[plan-harness-workdir-no-board-rules]]) from two signs together, and the
specs kept the wrong one (the field), not the real one (a work dir holding only input.kicad_pcb).

**How to apply:** a rules check in any spec = (1) the board's rules-in/ (or work dir) holds input.kicad_dru and
input.kicad_pro, (2) log.json minima.min_clearance equals the board's own .kicad_pro min_clearance. Before writing a
check on a log field, rg where the field is filled.
