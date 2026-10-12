GOAL. The placer keeps the copper of free parts off netless copper it must not touch (another part's copper-layer
segments, and the board's own text and graphics on copper layers), and the result is registered as candidate
placement-v6 = placement-v4's command + one new switch (line placement, step 13; it counts when its Referee result
exists). Tier: zero shorts, which ranks above completion. Follows pcb-uls7 (word PLACER-SHORT; its handoff
comms/handoffs/builder/2026-10-12-pcb-uls7.md).

WHAT IS KNOWN (stored Referee rows and DRC files; informational; runs/lead/plan-084409/look.py, look.json).
- place-v2, placement-v4 run 2 (runs/eval/placement-v4-place-v2-e7-r2/place-v2/<board>/placed.kicad_pcb, p0_drc.json,
  routed_drc.json; run 1 beside it in ...-r1). DRC entries in the placed board BEFORE routing that have a netless
  item: clock_cb2 10 (5 shorting_items: pad 1 of R4 on 5 netless F.Cu segments of C7; 5 solder_mask_bridge),
  NavigationThing 6 (3 clearance at 0 mm: pads of LED11 and LED12 on the board text 'Robotika Brno' on F.Cu; 3
  solder_mask_bridge; T1 reads 1 there), LED_port-status 16 (solder_mask_bridge; kind not read by anyone yet).
  All are PLACER-MADE by your pairs.tsv (the human-placed boards have none:
  runs/referee/place-v2-release/drc/<board>/p0_reference.json).
- place-v1, placement-v4 (runs/eval/placement-v4-place-v1-p1-e7/place-v1/<board>/): raw entries with a netless
  item: 74Logic_SA_ADC 7, motor-3xdrv8833-hw_ver1 1, rgb-led_rgb-led-v2 1. NOT classed against the human-placed board.
- ThinkerShield and WeatherSpot carry copper_edge_clearance entries: that is placement-v5's switch (--copper-edge),
  NOT this task. placement-v6 does not include --copper-edge.
- EXPECTED WORTH, so nobody is surprised: no gain by the mean T2 rule is expected from this alone (NavigationThing's
  4 open connections and clock_cb2's 1 are worth .0015 of mean T2; LED_port-status leaves the same 16 open under the
  human placement). The worth is the shorts: NavigationThing's T1 1 -> 0 and clock_cb2's 5 shorts, which the scorer
  does not count today (the Referee is asked whether P0 must fail them).

ITEM 0, first, no routing. (a) ROUTING GATE, read again before every wave of item 3: `bd show pcb-ne85`; a note
that starts HIDDEN TEST LAUNCHED with no later note starting HIDDEN TEST ANSWERED or HIDDEN TEST ERROR means NO
Freerouting in this step. (b) Premise: for the three place-v2 boards name each netless item's kind (another part's
footprint copper, board text, board graphic), the part of the pad, and whether that part is free or fixed; say
what LED_port-status's 16 entries are. If the pads are not of free parts, stop and close with that finding.
(c) Class the three place-v1 boards' entries against the human-placed board (KiCad DRC only).

ITEM 1, the change, in router/place/ only. A switch on the placer's command line, OFF by default: with it off,
v4's command gives v4's placements byte for byte. With it on, no pad of a free part ends on or within the board's
clearance of a netless copper-layer item of another part or of the board, and no netless copper-layer item of a
free part ends on another part's pad. A part that cannot be placed so is placed as v4 would and counted in the
placer's record. Tests under tests/: (a) switch off: positions and rotations on clock_cb2, NavigationThing,
LED_port-status and two boards without such entries equal the stored v4 placed boards; (b) switch on: KiCad DRC
of the placed clock_cb2 has 0 shorting_items and of NavigationThing 0 clearance entries with the text. (b) must
fail with the switch off.

ITEM 2, the screen, placer and KiCad DRC only (no Freerouting; allowed beside a live hidden test). All 35 place-v2
and 34 place-v1 boards with v6's command (v4's: --channel 1 --spread 2, plus the switch; the form of
placement-v5's check is in runs/builder/placement-v5/README.md). Per board: the p1 scorer's placement check (P0);
DRC entries before routing by type beside v4's stored count; whether the placement differs from v4's stored
placed board; placer wall seconds (cap 300 s), the 5 longest listed.

ITEM 3, routes, only with the gate open. Each place-v2 board whose placement changed: 2 routes of the new placed
board through the end-to-end scorer with the pinned router (fr-keepout v21, 300 s, seed 0), as your earlier
measures did (bd show pcb-i2xa). Beside v4's stored rows r1 and r2: T1, open connections, T2, clean, DRC entries.

REGISTRATION RULE, fixed before the data. All five, or no registration:
R1 P0 passes on 35 of 35 and 34 of 34.
R2 clock_cb2 and NavigationThing: 0 shorting_items and 0 clearance entries with a netless item before routing.
   (Solder-mask entries with a netless item on the three boards: report the count left, target 0, not a rule.)
R3 No board has more DRC entries before routing, of any type, than under v4's stored placement.
R4 Every board whose placement changed had a placer-made entry with a netless item under v4. A changed board
   outside that set: one more try, as a repair pass after v4's placement that moves only the parts in contact;
   still outside = no registration (placement-v5 moved 8 placements for 2 target boards and read no gain).
R5 Item 3, each changed place-v2 board, both routes: T1 0, no shorting_items in the routed DRC, T2 at least v4's
   lower stored T2 on that board minus .03.
Registered: router/candidates/placement.json version 6 = v4's command + the switch; registry entry and run card as
for placement-v5; close reason names the commit and "pending: no Referee result". Not registered: close with the
rule that failed and the table; router/candidates/placement.json stays as it is.

STEPS AND LOAD. Step 1 (this cycle; your step ends before the Referee's launch): items 0 and 1, then item 3 for
the changed boards among the three place-v2 targets if the gate is open (no wave started after minute 40 of the
step), then item 2 as far as it gets. Later steps: the rest of item 2; item 3 only with the gate open, else
leave the bead in progress with a note and stop. Pin every process to CPUs 8-15 and 24-31 with
os.sched_setaffinity inside the script (taskset is refused), at most 4 boards at a time, foreground calls that
each end inside 10 minutes, nothing in the background; uptime's load before and after each wave in the notes.

DONE WHEN. placement-v6 is registered by the rule, or the bead is closed with the failed rule and
runs/builder/placement-v6/README.md holds the table (one row per board, both suites). All numbers informational.
BUDGET. 3 builder steps at most; about 12 routes.
