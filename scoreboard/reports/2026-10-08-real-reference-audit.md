# Real-reference audit (pcb-2rk): why built GitHub boards score T2 < 1 under e3
Status: skeleton (Step 1). Method: runs/referee/ref_audit.py = scripts/build_boardset.process check
(strip_board, teardrop-free reference, eval.metrics.tiers) on runs/tmp/_upgraded/<bid>.kicad_pcb + .kicad_pro.

| board (bid short) | Cu | req | T2 manifest (after refill) | T2 here | T3 | deleted | zones stripped | rounds | top types | cause |
|---|---|---|---|---|---|---|---|---|---|---|
| emard ulx3s (3848da) | | | .374 | | | | | | | |
| PocketBeagle (86a185) | | | .186 | | | | | | | |
| fomu tomu-fpga dvt (c65882) | | | .009 | | | | | | | |
| OLIMEX ESP32-PoE G1 (73afce) | | | .351 | | | | | | | |
| Vectorscope (fed669) | | | .475 | | | | | | | |
| hackrf operacake (a36941) | | | .674 | | | | | | | |
| splitflap chainlinkDriver (af8cb6) | | | .861 | | | | | | | |
| LibreSolar mppt-1210-hus (c08716) | | | .979 | | | | | | | |
