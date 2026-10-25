task: pcb-y21l [E092] — done (closed)
did: ran `tools/gpu-run e092 python3 router/e092_launch.py run` -> job e092-20261024-182706
 (arms 0,3; boards bobc_matrix_clock, clock_cb2, kitspace_120-channel-test-board; PCB_E091=1 PCB_STAGES=1; tag e092run).
 Noted in E092 step 3 of 4.
not done: results not read (job still running when I stopped).
next: poll `tools/gpu-run --status e092-20261024-182706` (log runs/jobs/e092-20261024-182706/out.log).
 When done, per board compare opens and errors arm 3 vs arm 0, plus autopsy causes on 120-channel
 (uv run python tools/autopsy.py board <routed> --input <input>). Pre-ruled check is in `lab.py exp show E092`.
 E092 budget: 1 step left after this (step 4 of 4) for the read.
