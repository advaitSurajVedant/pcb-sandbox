# Draft for next PLAN: bus core at each net's own pitch (main bet once a slot frees)
Carries D002, D003 (and D008's "bundle" part). From E087's lesson. `exp similar` checked 17:05: E059 0.37, E061 0.25 (no rule fix).

lab.py exp new --lever core --directive D002 --budget 3
- title: Bus core at each net's own pitch: lanes at their own width and gap, capacity from those pitches
- target: "wires and free on bobc_matrix_clock, clock_cb2, kitspace_120-channel-test-board: our core lays 2 of 226 bus
  nets; E087: other-net clearance at the core's single worst-case pitch rejects 72/65/100% of bus nets, capacity cap
  95/87/48%; designer buses + v48 finish all 3 (v48 alone 0, 1, 66 opens)"
- idea: the core spaces every lane at the board's worst-case pitch (widest class width + mask-raised clearance; kitspace
  c=0.518, pitch 0.696 vs designer 0.178 wires) and sizes its coarse capacity from it, so it sees no room.
- change (router/ bundle core only): per-net width and clearance from the net's class; track-to-track gap = the board's
  clearance rule, mask margin only to pads; capacity cap from the sum of the bus's own pitches. Nothing else.
- check (pre-ruled), E086's arms on the 3 boards, 1 run each: (a) bus nets the core lays legally (now 2/226) and E087's
  replay on the core's new copper; (b) arm 3 (core buses + v48) opens AND errors per board vs arm 0 (v48 alone 0,1,66)
  and arm 1 (designer buses 0,0,0). Core lays >= 113 of 226 AND arm 3 clean on clock_cb2 and 120-channel -> register
  core+v48 for a dev-v2 screen. Lays >= 113, arm 3 unclean -> next part = where lanes go (corridor choice: 3/13/14% of
  designer length inside the core's corridors). Lays < 113 -> stop; lesson names the test that still rejects.
- steps: s1 code + self-check (E087 replay script: scripts/e087_replay.py, counts laid nets, no FR); s2 arm-3 job via
  gpu-run (router/ script, dry through imports first); s3 read + register or stop.
- builder bead: "[E<n>] Lay bus lanes at each net's own width and gap" -l role:builder -p 0.
