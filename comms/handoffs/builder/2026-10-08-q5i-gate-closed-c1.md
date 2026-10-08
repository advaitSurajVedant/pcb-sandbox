task: pcb-q5i  status: IN PROGRESS (claimed, no work done)
Gate not open: `tools/gpu-run --status v5-seeds-20261008-014937` prints "not running and no exit code (killed or crashed)", empty out.log. The bead needs an exit code before any router/ edit or KiCad/Freerouting process, so I made none.
next: lead/supervisor decide whether "killed or crashed" opens the gate (or relaunch v5-seeds); then builder starts pcb-q5i (and pcb-xks launch of v6-wip).
