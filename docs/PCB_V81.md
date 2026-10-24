# pcb 8.1: diagnosis first (approved 2026-10-24)

## What we found
The owner: "it's not clear what exactly is failing as a part, not just the whole thing." So we took the champion
(Router v40, 45 of 56 boards clean on dev-v2) and, for each of the 11 boards it never gets clean, asked why each
connection still open is open. 694 connections are open:
- free, 436 (63%): a path existed on one layer at the wire's width; the router stopped before it. 363 of them are on
  Aleste. On 7 large boards the run takes 570 to 580 seconds: the time cap.
- via, 212 (31%): the only way is through a layer change, and a via fits. The router is starved of vias, not overusing
  them: it puts 3 to 30 times fewer vias than the designers (Aleste: 35 against 1041; Balthazar: 60 against 723; PSLab:
  7 against 174).
- wires, 32 (5%): other nets' wires block every way (karabas's bus: 21).
- walled, 14 (2%): pads or the edge wall it in, mostly ground nets that the designers join with copper pours.
Crossings: on Aleste, 1652 connections cross each other 9,099 times as straight lines; the best split onto two layers
still leaves 2,807. The designers plan this first (which connections go on which layer, where the vias go, in rows);
our router doesn't plan it at all.

Why the learning tries failed: their labels measured whether a run came out clean (noise from the router's process, not
the board), the data was 10 to 50 boards, there was no partial score for a half-finished board, and nobody could see
which part of the process failed: the difficulty net reached AUC 0.45 to 0.58 (a coin is 0.5), the route-map net
overfit 10 boards, the finishers failed because the opens they targeted were the ones with no room.

## What changed
1. tools/autopsy.py: the autopsy of every scored run (runs/autopsy/), each open connection with its cause and the
   wires in its way, our vias against the designer's, the crossings, the runtime. The dashboard's Diagnosis tab draws
   it; the lead's brief starts from it.
2. Step snapshots: the router keeps its board after each stage (PCB_STAGES=1), so we see which stage loses which
   connections. The first experiment adds them to Router v40 without changing anything else.
3. The partial score, live connections: the connections done plus the open ones that still have room, over all. A
   half-finished board gets a number, so a model or a search can learn from partial progress.
4. Every experiment names the cause and boards it attacks, and its verdict says how that cause changed. Models get a
   card: what they predict, from what, the baseline they must beat, train and held-out numbers, why they fall short.
5. Your two ideas went in as directives: route as much as possible without vias first; split the connections that
   would cross onto the other layer.
