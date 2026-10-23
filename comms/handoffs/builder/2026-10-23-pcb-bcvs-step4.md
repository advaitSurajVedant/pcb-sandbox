# Handoff pcb-bcvs core step 4 (builder)
Result: M1 NOT met; bundle-core-v1 NOT registered. Task pcb-bcvs stays in progress (not closed: the milestone is open).
Fixed: ESPLux (nets whose class has other via sizes are left to Freerouting); core time cap 25% of budget; via drill min-hole rounding (model.via_dims + write.fix_drills; both read board.design_settings.rules). Share 82% on the first 6 boards (AVR needs budget 600: 27 of 35), 76% over 10.
Clean: 7 of 10 tried. Lost: ThinkerShield (1 open IORef: track end to pad), bypass_crossmix (1 open +5V), NRC2016_usb_sio (9 open PTH bus nets, v40 clean). Table: runs/builder/bundle-core/step4/table.md. Only 10 of the 39 small/medium boards were run.
Next (step 5): look at the ThinkerShield/bypass open (core track end not joined to its pad, or dangling-clean removing it?); NRC: bus nets boxed in by core lanes (maybe skip lanes whose leftovers get no room); then the other ~29 boards; register when clean >= 26+11.
Notes: heredocs and for-loops with $var are rejected by the Bash filter; use Write + scripts/. e2e script uses budget 300 in e2e_set.sh; call scripts/bundle_core_e2e.py directly for 600.
