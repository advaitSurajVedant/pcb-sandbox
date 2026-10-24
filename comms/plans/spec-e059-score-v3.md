Goal: the Referee's screen that decides E059 (milestone M1 of the owner's bus-router directive D002). Read `python3 tools/lab.py exp show E059` first.
Starts when: pcb-hv2c is closed AND bundle-core-v3 is registered (`python3 tools/lab.py version` list / its run card in registry/runs/). If pcb-hv2c closed without registering it, close this task "not registered".
Run: one screen run of bundle-core-v3 (command from its candidate file and version map) on dev-v2's small and medium boards under e11, same recipe as the bundle-core screens before it (runs/jobs/e11-bc2-screen-20261023-080644/cmd.txt), as a gpu-run job; read it in a later step.
Check (ruled before the run): M1 met = no T0 or T1 failure and at least as many clean boards as Router v40 on the same boards in its e11 runs (26 small + 11 medium = 37). Name each board v40 had clean and v3 lost, with the stage that lost it (core, hand-off, Freerouting), and the core's share of bus connections from the router's summary lines.
Done when: the report in scoreboard/ and `python3 tools/lab.py exp verdict E059 ...` with the result.
Budget: a launch step and a read step.
