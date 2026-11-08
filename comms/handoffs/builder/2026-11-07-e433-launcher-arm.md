# Builder handoff (informational): E433 step 1, 120-channel 0.23 arm in the combined launcher (pcb-78rvs, closed)

Order: add 3 runs of v63 on 120-channel with E432_FLOOR=0.23 to the E429/E413 launcher. No job launched.

Done
- router/e429_e413_launch.py: new floor_job (kind "e433"), tags f1 f2 f3, full budget 1494 s, PCB_STAGES=1, no pour guard.
- Order: E413 on, E429 r1, f1, r2, f2, r3, f3. Dry listing: 18 jobs, cap rule kept (ceiling 18).
- Board key is kitspace_120-channel-test-board (task text said "-test").
- Rows: runs/builder/e433/<tag>/rows.jsonl; boards kept in .../work/<board>/routed.kicad_pcb.
- Reading guide and gate: runs/builder/e433/s1.md. Edit script: scripts/e433_patch.py.

Not checked: the new arm has not run; first real test is the launch (pcb-gh3ld).
Next: pcb-gh3ld launches the job; then read each arm run against v63's 3 runs per s1.md.
