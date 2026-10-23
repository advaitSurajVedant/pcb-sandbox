# line_gain: router v40 vs v37's re-bar (e10 runs 1-3 + run 4's first 20 of 56 rows), dev-v2, e11

line_gain: yes, rule: program.md gain rule (Plateau and pivot rules), 3 candidate runs against the bar (e10 r1-r3 + run 4's first 20 rows, amended stop rule), flippers count nothing: 1 more large board clean in every run, with no board lost, no T0/T1 added, mean T2 within 0.005; clean in every run 45 vs 42 (gained 1, large 1; flippers clean in every candidate run 2, not counted), lost 0, T0/T1 added 0, mean T2 +0.000259; mean T2 change vs the 3 complete runs +0.000301 (ok)

Bar: clean in every bar run 42 (small/medium/large 25/10/7); v40 clean in every run 45; gained ['pcbench__mppt-2420-hc_mppt-2420-hc']; lost []; T0/T1 added [].
Mean T2: v40 0.982514, bar (4 lists) 0.982255 (change +0.000259), bar (3 complete runs) 0.982213 (change +0.000301).
Run 4 rows read: 20; unclean among them: ['pcbench__Aleste-520EX_aleste', 'pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4', 'pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield', 'pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator'].
Rules: the .json's rules field (read_amended.py docstring). The unread rows could still change: see beside.
