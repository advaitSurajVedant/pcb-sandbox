# Handoff: referee, pcb-mrxc step 2b-i (R6 fine-pitch check), cycle 20261015-001936-c1
Status: R6 done and refrozen, one side effect found and not yet fixed; parts (2) done, (3) not reached. About 58
calls, foreground. Numbers are informational. The task stays in progress.

## R6 split (before the fix; runs/referee/pcb-mrxc/s2bi-r6.json, s2bi/r6/read-0.65.json)
Scorer's own DRC re-run on 2b-0c's designer-copper boards (counted types equal 2b-0c's on 90 of 91; 74Logic differs
by 1 clearance error). Counted S-fab errors 2740, by place (fine pitch = pin pitch at most 0.65 mm):
- at a fine-pitch part's pads: 46 on 2 boards (44 on 74Logic_SA_ADC, 0.65 mm TSSOPs U6..U27, designer gap 0.10 to
  0.147 against the standard 0.15; 44 would pass at the advanced gap 0.10);
- within 0.5 mm of a fine-pitch part's pads: 256 on 12 boards (99 pass at 0.10, all 74Logic);
- elsewhere: 2438 (annular ring 1466, via pad 305, edge 130, drill 78, clearance 459 = the designer's own choice).
Rule-set fault found: make() loosened a part only where its PAD gaps were below the class clearance; a 0.65 mm part
with 0.25 mm pad gaps got nothing although the designer routes 0.10 mm next to its pins.

## Fix (eval/rulesets.py, e9 content, unreleased)
pitch() (smallest centre distance of pads with different numbers on a shared layer); FINE_PITCH 0.65; a fine-pitch
part gets the advanced gap 0.10 at its pins (same courtyard condition; no courtyard: memberOfFootprint), necks worked
out as before. Tests: eval/tests/test_rulesets.py 11 pass (2 tests updated for the new rule, 2 new).
Refrozen both rs suites (s2bi/freeze_r6.py, old tree in s2bi/bak/rs): only input.kicad_dru, input.rules.json and
input.designer.json moved, on 15 dev-v2 and 10 place-v2 boards; board, project, required, layout files keep their
sha256; designer error counts unchanged (917 and 40 on the moved boards).

## Control re-run on the R6 rule sets (s2bi/control4.py = control3 unchanged; runs/referee/pcb-mrxc/s2bi.json)
Same 7 failures, same causes, all non-failing under R7 -> R3 PASS. Clean (zone-excused) per size band, before -> after
R6: small 10 of 38 -> 10, medium 0 of 31 -> 0, large 0 of 22 -> 0 (T0 computed 2 -> 2). 74Logic: fine-pitch errors
44 -> 0 at pads, 99 -> 6 near; clearance -22 net.
SIDE EFFECT (not fixed): 4 boards with zones moved the wrong way: solder_mask_bridge +140 (srambo +77, Horticulture
+49, karabas +14), starved_thermal -12, and 74Logic's clearance errors moved from the fine-pitch parts to elsewhere
(~120 new ones at 1.27 mm parts and off-part). Every moved board gained fine-pitch rules and carries zones
(s2bi/zone_check.py). Likely cause (my reading, not yet proven by a KiCad test): the condition
`A.intersectsCourtyard(ref) || B.intersectsCourtyard(ref)` is true for a ZONE (or a long track) that crosses the
courtyard, so the zone fills at 0.10 against everything on the board while the DRC pairs that do not match the rule
want 0.15. The tight-pad part rules that existed before R6 have the same form.

## Part (2): required lists on the designer-short boards
Horticulture D101.1 and kitspace_Control T19.1 (the shorted pads) are in no required group: no join crosses the shorted
nets. Every group of all 91 boards sits on one suite net, except 1 group on stm32f407riser whose pads read 2 nets when
looked up by footprint uuid and pad number (not the short boards; to look at: likely a repeated pad number).

## Next (2b-i continued, then 2b-ii)
1. Keep zones out of the part rules (both kinds), e.g. `A.Type != 'Zone' && B.Type != 'Zone' && (...)`; check KiCad's
   reading on the 5 moved boards first, then refreeze (s2bi/freeze_r6.py diff), control4 + r6.py --tag=s2bi rerun;
   expect mask bridges back to 2b-0c's and 74Logic's fine-pitch errors still gone.
2. stm32f407riser's 2-net group; (3) the 3 designer lists capped at 199.
3. Then 2b-ii: pins (test_p1_release), eval tests green, the e9 name request.
Medium and large designers' boards stay 0 clean after R6: per R6 that goes to the human as information (No answer
needed). The blockers there are fab-standard limits the designers did not meet: annular ring 0.13 (1466), via pad 0.6
(305), clearance 0.15 (459), edge 0.3 (130).
