# pcb-b2ey (E175 step 1): closed, pre-ruled stop
No version registered, no router code changed. Numbers informational.

Replay of 120-channel's saved plan session (scripts/e175_replay.py, runs/builder/e175/replay.json):
- After import: 17 open, 164 rule errors, 0 shorts. All 164 are front solder-mask bridges: 144 pad-track, 20 pad-via. Freerouting copper next to other-net pads. No clearance errors at all.
- Legalize (MASK_BRIDGE on) deleted 283 items over 3 passes (96/118/69). Result: 73 open, 41 errors (dangling stubs). The old run had 67 open.
- The saved session was already widened by the old code. Widen adds 0 in saved, legacy and fixed modes, so the three runs are identical. v41's fix cannot change this session.
- GO-import fails (73 > 25). GO-planner fails (no clearance shortfall to widen).

Lead: the loss on the plan path is the solder-mask bridge rule, not widening or planner clearance. Next idea: make Freerouting keep Freerouting copper clear of other-net pad mask apertures (a larger pad keepout margin for front-layer wires), or remove only the one segment at the bridge instead of whole connections (legalize leaves dangling stubs). Caveat: the saved ses was widened before it was stored; a truly raw session was not kept.
