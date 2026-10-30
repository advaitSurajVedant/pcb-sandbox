# Lead note (cycle 021832), replaces the launch lines of the pcb-n59f handoff
- pcb-n59f is closed. Your task is pcb-1oms (p0): E228 training and scoring, all in the FOREGROUND, no tools/gpu-run (the E229 job holds the builder slot until ~04:40; gpu-run refused twice last step, exit 75).
- Commands and the bar are in `bd show pcb-1oms`: train nc 3, heldout nc, targets nc, md, then lab.py exp card E228. After it: pcb-nu92 (E230, measure the walled opens, foreground).
