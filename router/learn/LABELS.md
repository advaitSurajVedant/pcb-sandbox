# Designer-board labels (pcb-eun4 step 1)
Script: `python3 -m router.learn.label_boards [out_dir]` (system python3, needs pcbnew). Records: runs/builder/pcb-eun4/<suite>/<id>.json (git-ignored), ranking.json.
Summary (91 boards, all labelled, 0 missing; designer boards runs/fixtures/<id>):
- dev-v2: 56 boards, 30 with side-by-side groups, 169 groups, 11863 mm side by side, 363 via clusters, 9135 connections.
- place-v2: 35 boards, 24 with groups, 134 groups, 3601 mm, 179 via clusters, 4095 connections.
Definitions: side by side = other-net segments, same layer, parallel within 3 deg, edge gap <= 1.25 c, overlap summed per net pair and layer >= 3 mm (straight segments only; arcs ignored). Length counts each segment pair, so a wire beside two wires counts twice.
c = board default netclass clearance (88 of 91; the staged e9 .kicad_dru files carry width rules only, 2 had a clearance constraint).
Order = nets sorted from the side nearest the board centre outward: a PROXY for "inner wire first" (true bend side not derivable from straight segments).
Connections = sum(pads-1) per net, not KiCad connectivity; the Referee's required-connection lists (pcb-h325) are official.
Top 10 dev-v2 v27 target candidates by side-by-side length (groups, pads):
1 P8000_WDC_Emulator 4394 (9, 479); 2 karabas-nano-revB 3131 (22, 775); 3 tiny-8088_Computer 749 (9, 446);
4 kitspace_120-channel-test-board 575 (30, 378); 5 pwm-2420-lus 455 (7, 401); 6 ponchoeduciaaiot 336 (1, 211);
7 mppt-2420-hc 284 (10, 422); 8 74Logic_SA_ADC_SA-ADC 272 (11, 576); 9 4_digit_hex_display 241 (12, 188);
10 kitspace_Control_20Board 234 (9, 428). Note: 6 of the 10 have over 250 pads (large band).
