# pcb-txbd closed (E159 no rule); pcb-5ay0 (E158) job running
Informational numbers.
- E159: E155's 162.8 for PSLab came from tools/autopsy.parse_board reading 72 of 479 pads on the KiCad 5 input. router/fr_keepout/pick_fact.py (pcbnew via /usr/bin/python3) gives PSLab 336 conn, 11.7 mm2/conn; not wired into __main__.py.
- Dry on 56 boards (runs/builder/e159/s1.json): PSLab 11.7/336 and 120-channel 15.7/249 would be plan; 74Logic 14.9/446 sits between them and is clean under v40 e13 (0 DRC, T2 1.0); Horticulture 8.2/380 also clean. No area+floor rule passes the check. `lab.py exp stop` is lead-only: the lead must stop E159 (result/lesson text is in bd close reason of pcb-txbd). Step was counted.
- E158: job e158-20261026-232010 launched 23:20 (64 runs, 450 s cap, 24 wide). Next: `tools/gpu-run --status e158-20261026-232010` (run alone, bare), then read runs/builder/e158/spread.jsonl -> s1.json (per board seed0/best/worst/mean), `exp step E158 --note` GO/STOP per the pre-ruled gate. pcb-5ay0 still in progress.
- pcb-x9s0 (E156 launch) not started; gpu-run slot may be shared with E158's cores.
- Sandbox quirks: Bash rejects commands containing `%`-format/braces in heredocs; mkdir must be its own call; tools/gpu-run must be alone as first word.
