# Builder handoff (informational): pcb-ooguo, E369 step 9, job still running
State: job e369-plain-20261105-040215 still running, 60/68 rows in runs/builder/e369/plain/rows34.jsonl (last: zx-sizif-128 BO8).
No gate decision, no version registered, no referee bead. Step counted on E369; task left in progress.
Seen so far (rows, not yet judged):
- oskirby_logicbone: V0 "err:group start", BO8 "err:all plan variants failed".
- poncho_fpga_fpga-dongle: V0 "err:group start". These count as missing for V0, not as BO8 gains.
- Aleste V0 error cause (one grep in the lay) not yet done.
Gate reader: router/e369_e365_gates.py reads the older step-4 row files, not rows34.jsonl; it does not apply here.
Next step: when the job ends (tools/gpu-run --status e369-plain-20261105-040215, bare), write a small reader for rows34.jsonl:
 pooled share pick vs V0 (+.02), per-board time max(2x V0, V0+300 s), Aleste wall vs 3093 s and vs 1500 s (report both),
 plain vs designer-informed V0 table, name the variant settings the pick chooses among. If it passes: register the version
 (lab.py version add, map, input-only), plus referee bead '[E369] score <version>'. If not: name gate and numbers.
