# Builder handoff (informational): pcb-efilf (E369 step 5, parallel variant lay) closed

- Change: router/fr_keepout/plan_best_of.py lays the K variants in a ThreadPool of lay subprocesses (workers = min(K, cores//2)). PCB_PLAN_PAR=0 gives serial.
- Parity (best-of-4, sbs pick): kitspace_d20_tri_r0.2 (2 runs) and headstage_adapter give the same pick, scores and kept mm as serial. Rows: runs/builder/e369/par/rows.jsonl. Headstage 193 s serial -> 59 s parallel; kitspace 337 -> 155 s (noisy, the E365/E369 job was running).
- Gate reader router/e369_e365_gates.py now prints: wall = max(var_secs) (sum, boards over 2x V0, Aleste wall vs 1500 s) and own-sbs share default / best-of-4 / best-of-8.
- Partial rows (n=14 of 34): share default .175, best-of-4 .213, best-of-8 .220; Aleste wall 1161 s (pass); 1 board over 2x V0 (Teensy). Serial sum is still 6.57x V0; wall figures are inferred from per-variant times, not from a parallel run.
- Job e369-e365-20261105-000348 still running (15/34); left alone.
- NEXT: pcb-9xyy8 (read the 34-board gate, register v61 + parallel best-of-K as a version). pcb-gx8rx (karabas identical variants) untouched.
