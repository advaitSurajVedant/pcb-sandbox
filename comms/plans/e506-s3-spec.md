Goal (E506 step 3 of 4; D012; lever finish). This is a rules-match BUG FIX: our DSN leaves out rules the evaluator enforces, so it is allowed although the Freerouting step is frozen for settings. First run `python3 tools/lab.py exp show E506` and read runs/builder/e506/call.md and table.md.

Background: s1 found why legalize deletes Freerouting's wires. ExG 19 pass-1 conflicts: 10 are 2.3 um under the 0.2032 mm class gap (rounding), 4 are Power-class wires at 0.0762 mm (unexplained), 5 are a pad-local 0.77 mm clearance missing from the DSN. P8000 64: 59 are the 4.25/4.30 mm pad-local clearance of 5 unplated slot footprints (E170 named them) missing from the DSN, 5 board edge.

WARNING, already tried: E082 (version fr-keepout-v48) sent EVERY pad's own clearance to Freerouting. P8000 went 17 -> 5 opens, but free opens rose 416 -> 640 over the suite and 4_digit_hex_display and 74Logic_SA_ADC lost clean. Do NOT repeat that: scope the fix.

Steps:
1. No job: explain the 4 ExG Power-class conflicts at 0.0762 mm. Read the DSN our export wrote for ExG (v67 fr-work) and the board's net classes: does the DSN give the Power class (or its class pair) a clearance below the board's? If yes, it is a class-mapping bug; fix it in the same change. Write 3 lines in runs/builder/e506/power.md.
2. Change the DSN export only (no Freerouting settings), behind env flags so arms differ only by flag:
   (a) margin: add 0.005 mm to the clearances written to the DSN;
   (b) scoped pad rule: only for pads whose own clearance is LARGER than their net class clearance (P8000's 5 slot footprints, ExG's 0.77 mm pads), write that clearance for those pads alone; every other pad unchanged.
   Unit test: on P8000 and ExG the DSN carries the slot/pad rules; on 4_digit_hex_display and 74Logic_SA_ADC the DSN is unchanged except the margin.
3. Launch ONE job with tools/gpu-run (do not wait on it in the turn): v67 settings, one commit, arms PLAIN (no flags), A (margin only), B (margin + scoped pad rule); boards OpenHardwareExG_Shield, P8000_WDC_Emulator, 4_digit_hex_display, 74Logic_SA_ADC (the last two are the boards E082 lost). Not Aleste. Put the job id and expected finish time in the bead notes.
4. Pre-register in runs/builder/e506/gate.md: GO for an arm if total opens on ExG+P8000 are at least 5 below PLAIN, 4_digit_hex_display and 74Logic_SA_ADC stay clean, and DRC errors and shorts are no worse. Caveat to write there: s1 reproduced only legalize pass 1, not the full 41/147 deletion cascade, so the gate is on total opens, not on the free sub-cause.

Done when: power.md written, the flagged change and its test pass, the job is launched, gate.md written, `python3 tools/lab.py exp step E506 --note "..."` logged, bead closed with the job id. Do not read results in this step; step 4 (a separate bead) reads them. Budget: this is step 3 of 4.
