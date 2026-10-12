NOT ENTERED, INFORMATIONAL: grid packing on place-v2, run 3 under the id grid-place-v2-e7-aa3 was STOPPED at wave 2 because that wave is LOADED (the lead's rule on the bead); 8 of 35 rows, no mean T2, in no floor and no bar, no verdict; run 3 is taken again under grid-place-v2-e7-aa3b.

# place-v2 grid run 3, not entered (grid-place-v2-e7-aa3)

- Evaluator e7, scorer p1; suite place-v2 (sha256 de7d9abe, release commit 9bf28c5); source grid packing; tree commit edd0b0a.
- On disk: 8 of 35 rows, waves ['1', '2']; stopped at wave 2; LOADED waves ['2']; load.tsv samples inside a wave {'2': [['2026-10-12T03:33:53', 23.59]]}.
- 1-minute load before each wave {'1': 1.34, '2': 4.77}, after {'1': 6.26, '2': 4.83}. a wave is LOADED when a runs/state/load.tsv sample between its pre and post stamps or its post reading shows a 1-minute load above 21.4; a LOADED wave stops the run at that wave (the lead's rule 1, PLAN c20261012-012935).
- Waves took {'1': 4.48, '2': 4.48} min (2026-10-12 03:25:41 to 2026-10-12 03:36:30).
- No mean T2 (none: 8 of 35 boards are no suite number). Run 3 is taken again under grid-place-v2-e7-aa3b.
- Closing checks failed: none (8 checks).
- Load readings outside the recorder: a first burst was seen in the wait (1-minute load 23.05 at 03:21:49, gone at 03:25:30: 1.58) and wave 1 began after it at 03:25:41; 7 s after wave 1's post (6.26) a reading with nothing of the run running showed 9.35, so wave 2 was held until a reading under 6 (5.36 at 03:31:50); a second burst fell inside wave 2 (load.tsv 23.59 at 03:33:53; wave 2's post reading 4.83 with a 5-minute load of 9.09). Both were about half the size of the bursts of 21:02, 23:12 and 01:12 (1-minute loads 43 to 52).

Rows (informational):

| board | wave | P0 | T0 | T1 | T2 | T3 | clean | seconds |
|---|---|---|---|---|---|---|---|---|
| DasBlinkinput_Das_Blinkinput | 1 | FAIL | FAIL | - | 0.0 | - | no | 0.1 |
| ESP07-Breakout_ESP07-Breakout | 1 | FAIL | FAIL | - | 0.0 | - | no | 0.2 |
| FlashProgrammer_flash_programmer | 1 | ok | ok | 0 | 0.7730496453900709 | 2 | no | 265.3 |
| LED_port-status_LED_port-status | 1 | FAIL | FAIL | - | 0.0 | - | no | 0.1 |
| LiPoSensor_lipo_sensor | 2 | FAIL | FAIL | - | 0.0 | - | no | 0.2 |
| Mini-Ultra-8-MHz_RS-MINI-ULTRA-8M | 2 | FAIL | FAIL | - | 0.0 | - | no | 0.3 |
| NRC2016_z80 | 2 | FAIL | FAIL | - | 0.0 | - | no | 0.3 |
| NavigationThing_NavigationThing | 2 | ok | ok | 3 | 0.7777777777777778 | 32 | no | 263.9 |
