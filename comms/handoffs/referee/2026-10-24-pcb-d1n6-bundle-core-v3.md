task: pcb-d1n6 [E059] score bundle-core-v3          status: CLOSED
did:
- frozen.sha256 all OK; stop_check.py: action stop by rule (a) (5 of v40's 45 lost; Horticulture the only outside clean).
- Stopped job e11-bc3-screen-20261023-203924 (bare tools/gpu-run --stop). read_core.py mode stopped, line_gain no;
  req_list.py 39/39 "list".
- r1 clean 41 vs 45 (small 25/26, medium 9/11, large 7/8); no T0/T1. Core share small+medium 415/853 = .487.
- Lost: 4_digit_hex_display (core 30/30), NRC2016_usb_sio (14/44), Thremal-Printer (22/50), 74Logic (52/296),
  mppt-2420-hc (37/156); the core acted on all five.
- Wrote evaluated line "bundle-core@v3 9ce8423 no"; E059 verdict no-gain; report
  scoreboard/reports/e11-screen-dev-v2-bundle-core-v3.md.
notes:
- Kit runs/referee/pcb-yca1 (v3 state in place; move to v3/ before any v4 reuse).
next: nothing ready for the Referee. When eval/VERSION reads e12: record e12 (see the 10-23 pcb-7hmj handoff).
