---
name: plan-check-fixed-arm-input-in-dsn
description: A fixed-copper arm's input board can match the control's byte for byte; the fixed wires live only in fr-work/board.dsn — check there (grep -c "(type fix)") before trusting a long run
metadata:
  type: project
---
E322 T vs C (11-03): input.kicad_pcb identical size in both arms; only T's fr-work/board.dsn differed (347 KB vs 181 KB, 1968 "(type fix)" wires vs 0).
**Why:** a size-equal input looked like a void arm; the real check is the DSN. Cheap (1 call) and it decides whether a 3-hour run counts.
**How to apply:** at the first PLAN after a fixed-copper launch, cmp the arms' fr-work/board.dsn and count "(type fix)"; while the slot is held, give the builder an offline gate for the next launch (E326 lay coverage on other boards) rather than an idle read. See [[plan-untested-return-path-check-while-long-run]].
