# pcb 8.5: the plan-first core (approved 2026-10-29)

## What you saw
On karabas-nano (karabas-nano_karabas-nano-revB) the designer's bundling is plain to see: wires leave a part side by
side, stay together for most of their length, and arrive at the other part in the same or the mirrored order. Ours
start from different places, wiggle, and run in parallel for a short stretch somewhere in the middle. That isn't
bundling, and it doesn't help.

## What the lab had found
- E198: on karabas-nano the designer keeps 138 of 236 pin-row wires in 26 groups; we keep 87 in 21. All 9 of its
  wire-blocked opens are blocked by a group we split.
- E201: Freerouting alone keeps 1 of 19 groups together, with 198 vias.
- E200: ribbons fixed before Freerouting left 49 open connections against 22; E202: movable ribbons were ripped up
  (18 of 19). What both lacked is what the plan adds: all bundles planned together, with room kept for the rest, and
  layer changes as via rows.
The lesson: bundling has to be decided before routing, for all bundles at once; Freerouting routes one wire at a time
and can't do it.

## A bundle
The wires whose pins sit next to each other at both ends: neighbouring pins on one part going to neighbouring pins on
another, in the same order or the mirrored one. Power and ground nets are not bundles. `uv run python tools/autopsy.py
bundles <input.kicad_pcb>` lists a board's bundles with their pin ends.

## The core, step by step
1. Find the bundles (above).
2. Plan: a coarse grid over the board (cells of a few mm, each with its room in lanes per layer once pads, keep-outs and
   the edge are taken out). Each bundle's path runs over cells and layers. A layer change is a row of vias that has to
   fit where it is put, and a bundle may change layer as often as it needs: it can start on the top layer, go under
   another route through a via row, and come back up through another. All bundles are planned together, hardest
   first, with a cost that rises in passages used over their room each round until none is over (negotiated
   congestion, as in PathFinder). A bundle is never split.
3. Lay each bundle as a ribbon from its pins at the pin pitch, corners together, its via rows staggered to fit.
4. Freerouting routes the single wires, with the bundles fixed; then the finishing step.
This is close to what the commercial tools do (Cadence Allegro's flow planning, Altium's ActiveRoute) and to the
published bus planners (Wu, Ma and Wong, "An ILP-based automatic bus planner for dense PCBs", ASP-DAC 2013: 97.4% of
buses routed against 84.7%).

## The bundle score
For each bundle and each pair of neighbouring wires in it: the length they run side by side (same layer, parallel,
within about a track pitch or the pin pitch they left at), on our board and on the designer's. The score is the
designer's side-by-side length we keep (bundle by bundle, at most the designer's), over the designer's total: 1 means
we bundle everything the designer bundled. With it: the bundles' vias, and how many of them are in rows. It is in the
Diagnosis tab and the lead's brief; like all of the autopsy, it is a diagnosis, never a gain by itself.

## A neural net?
Not first. The rule (adjacent pins to adjacent pins) finds the bundles, and planning them is a search, which is where
the work is. A learned model comes in where the rule isn't enough: ranking plans and choosing where layers change,
trained on the designers' boards with the bundle score as its label, and judged against the rule on boards it didn't
train on.

## C++?
Not a port. A board takes up to 10,000 s because the time plan gives it that much and Freerouting (Java) uses it; the
rest of pcb is a small share. Our core's search is new code, so its inner loop may be C++ once a profile shows it is
the slow part (a small library built with g++, loaded with ctypes). The speed experiment also makes each answer
faster: the fast loop's boards run all at once, and unchanged stages are reused.

## Experiments started
1. The plan-first core (main bet, 6 builder steps; P1 to P3 above).
2. Speed: where the time goes, the fast loop in parallel, saved stages.
3. Which bundles the designers keep: the finder against the designers' boards (a diagnosis).
The 8.4 experiment "Bundle and layer plan before routing" is folded into the core.
