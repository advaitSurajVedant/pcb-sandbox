# Builder handoff: pcb-qehh step 20 (cycle 20261021-212905-c1)
Status: CLOSED, "no lever". Builder numbers, informational.
- Pour self-check: v38's mppt-2420 pour passes eval.integrity.compare (added_zones ok true) and metrics.tiers (clean_pass true, 0 opens/errors/shorts, zone_refill ok). scripts/qehh_pourcheck.py.
- PART 2A: NunchukRF opens (BOOT0, NRF_MOSI) are not widened nets; poncho has one widened (R14-Pad2) + GND. Mostly other nets blocked by wide copper.
- Switch built: opt-in --widest-first (widthfirst.py, DSN net order, widest class first), default off, tests/test_widthfirst.py.
- Fast loop (scripts/qehh_fast.py, v38 command + switch, e10 inputs, 600 s): NunchukRF 2 opens, poncho 1 open (= v38 pour alone), 5 control boards (mini-whip, deskbot, e202var, prog-cc, kitspace_trans_switch) clean. No target clean -> v39 not registered.
- Left: window is used up; lead parks bundle routing once v38's screen word (pcb-zbd6) is in. Note: run scripts with `uv run python` (eval imports shapely now).
