# Designer's own copper under the e9 rule sets (pcb-nxfh, informational, 2026-10-14)
In short: the designers' own wiring, copied onto 11 suite boards, mostly fails for two reasons. Most errors (1928 of
3200) come from the designers' stored copper-pour fills, which KiCad 9 judges stale; refilling the pours removes them,
so that part is the copy's fault, not the rules'. Most of the rest (1266) is the new rules being stricter than what the
designers built to: fab minimums above their vias and gaps, KiCad defaults their old files never had, KiCad 9 checks
their tools lacked, and class widths read as minimums. 15 errors break the designer's own rule; 3 are a net mismatch
of the copy. No scorer change made; the lead rules. Data: nxfh-designer-copper.json (rows per board and rule).
Boards: AmpOne + 5 a suite (by name: 2 large, 2 medium, 1 small); transplant = pcb-h325 control; counted errors.
(1) Frame: parts at the designer's x, y, angle: 1128 of 1129 (AVR's miss: an unnamed part); 0 items skipped. No offset.
(2) Fills: counted errors with the stored fills vs after a KiCad 9 refill under the rule set (pcb-nxfh/refill.py):

| board (suite, band) | stored | refilled | T-fill | T-net | S-fab | S-class | S-dflt | S-k9 | D-own |
|---|---|---|---|---|---|---|---|---|---|
| AmpOne (dev, large) | 385 | 12 | 373 | | | 8 | | 4 | |
| 4_digit_hex (dev, medium) | 255 | 149 | 106 | | 60 | | 3 | 71 | 15 |
| 74Logic_SA_ADC (dev, large) | 549* | 549* | 1 | 2 | 523* | | 11 | 13 | |
| AVR-ZIF (dev, medium) | 309* | 2 | 307 | | | | | 2 | |
| Aleste-520EX (dev, large) | 156 | 156 | 0 | | | | 89 | 67 | |
| ESPLux (dev, small) | 159 | 41 | 118 | | 14 | 22 | 1 | 4 | |
| DasBlinkinput (place, small) | 19 | 5 | 14 | | | | 3 | 2 | |
| FlashProgrammer (place, medium) | 442* | 180 | 262 | | 178 | | | 2 | |
| LED_port-status (place, medium) | 15 | 23 | 0 | | | | 15 | 8 | |
| NRC2016_z80 (place, large) | 422* | 8 | 417 | | | 4 | | 4 | |
| OpenHardwareExG (place, large) | 489* | 159 | 330 | 1 | 147 | | | 11 | |
| total | 3200 | 1284 | 1928 | 3 | 922 | 34 | 122 | 188 | 15 |
\* a type at kicad-cli's report cap: a lower bound.
(3) Classes, each with the rule's value vs the smallest the designer's copper uses:
- T-fill (transplant): stale stored fills, "zone clearance" etc.; gone after refill. Fix: refill the control's zones.
- T-net (transplant): the designer's GND/AGND track lands on a pad the suite board leaves without a net (74Logic U12.3,
  OpenHardware U1.38). Fix: the control drops designer copper on pads the router's input gives no net.
- S-fab (stricter): fab minimums. Clearance 0.15 vs the class's 0.1 (74Logic); annular ring 0.13 vs 0.089-0.127
  (4 boards; ESPLux shows -0.2, a via drill above its size); via diameter 0.6 vs 0.508 (FlashProgrammer).
- S-class (stricter): class width as a minimum per segment: 0.3 vs 0.2 (AmpOne), 1.25 vs 0.25 (ESPLux), 0.45 vs 0.4 (NRC).
- S-dflt (stricter, and misattributed): edge clearance 0.5 (actual 0.02-0.47 on 5 boards) and hole clearance 0.25
  (0.175) are KiCad defaults written by the conversion; the designers' KiCad 4/5 files hold no such rule, yet the rule
  set records them as "board's own stricter rule".
- S-k9 (stricter): KiCad 9 checks: dangling track/via ends forced to error (95 on 9 boards; same stubs in the
  originals, as warnings), solder mask bridges track-to-pad (74), thermal spokes under 2 after the refill (19).
- D-own: 4_digit_hex routes Power at 0.177 against its own Power class clearance 0.2286.
DRC of the old-format originals ignores the rule set's .kicad_pro, so it is no same-rules control; the transplant is.
