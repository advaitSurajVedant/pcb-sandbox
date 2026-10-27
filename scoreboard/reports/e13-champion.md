# e13 champion runs: Router v40 on dev-v2-rs2 (pcb-d7l7)

Three runs, fr-keepout@v40-e13-c1..c3, under e13 (budget 3 s per required connection, 600..7200 s). Compared with the
three e11 runs of the same router (fr-keepout@v40-e11-r1..r3; e12 changed no score, so e11 is the last full set).
Autopsies: runs/autopsy/fr-keepout@v40-e13-c*/dev-v2-rs2/. Scripts: runs/referee/pcb-d7l7/{report,sets}.py.

## Clean boards (of 56)
| run | e11 | e13 |
|---|---|---|
| 1 | 45 | 46 |
| 2 | 45 | 45 |
| 3 | 45 | 46 |

Mean T2: e11 .9831 / .9812 / .9833; e13 .9886 / .9889 / .9880. T0 failures 0, T1 0 in all six runs.
Gained (clean in all 3 e13 runs, in no e11 run): Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4.
Lost: kitspace_dropbot-front-panel (clean in all e11 runs, clean in only some e13 runs: it has a 615 s budget and
finished at 251..556 s; a seed-free router, so the spread is load/timing).

## Time used against budget (runtime s: c1 / c2 / c3, budget; e11 run 1 in brackets)
41 boards have the 600 s floor; 15 are above it.
- Aleste-520EX: 4939 / 4934 / 4935 of 4956 (571). Uses the whole budget; still not clean.
- karabas-nano: 1836 / 1772 / 1836 of 1857 (577). 74Logic_SA_ADC: 1028 x3 of 1347 (493).
- PSLab 996 of 1017 (578); 120-channel 725 of 747 (578); OpenHardwareExG 761..1044 of 1149 (548).
- mppt-2420-hc 366..727 of 969; pwm-2420-lus 363..561 of 942; Balthazar 587..861 of 957; Horticulture 360..963 of 1152.
- AmpOne, Control_20Board, tiny-8088: 37..159 s, budget unused.
Large boards now use nearly all of their budget; four of them finish within 3% of it.

## Free-path opens (autopsy cause "free", total over the suite)
e11: 416 / 649 / 415. e13: 63 / 49 / 68. Other causes: via 212/160/200 -> 146/115/164; wires 53/72/58 -> 65/98/53;
walled 13/14/15 -> 14/13/14. Total opens 694/895/688 -> 288/275/299; unclean boards 11 -> 10/11/10.
The free-path opens fall by about 85%, nearly all on the large boards that now get time.

## Reading
Under e13 the champion is 46/45/46 clean (mean 45.7) against 45 under e11: about +1, within what one flaky board (dropbot)
explains. Mean T2 rises by about .006. The new bar for promotions is these three runs.
