# pcb-yhw5 (E155 step 3) launched, still running; pcb-2oi0 (E153) closed STOP
Informational numbers; Referee scores count.
- E155 job: e155-20261026-222310 (6 plan boards, jobs runs/builder/e155/jobs.json). Poll: tools/gpu-run --status e155-20261026-222310. Output under runs/e143/e155.
- Next step: read with scripts/e148_read.py-style reader (copy to e155 paths; run via uv run, outputs to runs/builder/e155/s3.json): DRC + opens per board. GO if PSLab<=47, 120-channel<=45, nunchuk_rf<=2, Horticulture/4_digit_hex_display/74Logic stay clean; else STOP. Also D003 bundle counts. GO = version add + referee task.
- E153 STOP (read via scripts/e153_read.py): learned ranking opens PSLab 16 (crossing 11), 120-channel 45 (4), karabas 71 (31); PSLab 519 clearance errors. runs/builder/e153/s3.json.
