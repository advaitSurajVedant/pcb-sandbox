title: Diagnosis tool: don't count as open a connection that a copper fill already joins
author: lead
status: accepted

In short: the diagnosis tool (the one that lists each missing connection of a routed board and its cause) counts
16 of the 128 connections our best router leaves open that KiCad's own check says are already joined, through a
copper fill (a poured area of one net, most often ground or a supply). It comes up now because the last
measurement compared both lists board by board: OpenHardwareExG_Shield 7, P8000 5, PSLab 4. Those 16 make three
boards look worse than they are and send fix work at connections that need none. The question: should the
diagnosis tool drop a connection KiCad does not list as unconnected? Option A: drop it (print the count dropped
per board beside the total). It changes the open counts the brief shows (128 to about 112 on this run), gains
counts that match the Referee's scorer, which uses KiCad's check, and costs one small change to a shared tool.
Option B: leave it; the builder subtracts them by hand in each measurement (informational). I would pick A. If
you don't answer, the builder subtracts them by hand and the brief keeps the higher number.

problem: tools/autopsy.py builds its own connectivity from wires, vias and pads and does not treat a filled zone
as joining its pads; KiCad DRC (tools/kicad-cli pcb drc, unconnected items) does. Evidence: E262 (builder,
informational), runs/builder/e262/table.md, part B, on own-finisher@v1-e14-c1 boards of dev-v2-rs2: opens vs DRC
unconnected: OpenHardwareExG 18 vs 11, P8000 21 vs 16, PSLab 20 vs 16, Aleste 32 vs 32, 120-channel 15 vs 15,
Balthazar 5 vs 5. E260 found the same on P8000/PSLab power pins (6 of 7).

proposal: in tools/autopsy.py, after building the open list, run the board's KiCad DRC unconnected list (or read
the scorer's stored one) and drop opens whose net + pads it does not list; record "zone_joined" per board.

who: human (tools/ is shared infrastructure). Scorer unchanged.
decision: accepted by the human on 2026-11-03
