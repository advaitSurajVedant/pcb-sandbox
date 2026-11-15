---
name: plan-all-targets-closed-waiting-for-owner
description: Before writing WAITING FOR OWNER, map targets to closers per lever and per board; an open directive needs a carrier; 'nothing close' on a near-clean board is one (E559->E560 Balthazar, 11-15)
metadata:
  type: feedback
---
E559 MATCH closed the Aleste legalize line (E156, E556-E559). Before writing a "next target" bead I checked each stage-table line against closed experiments: ExG walled = 0.508 mm power wires at 0.5 mm pitch (necks E230-E555, fill E260), never-laid karabas/PSLab/120-ch (E525, E533, E531/E532/E549), near-clean boards (E172). I first wrote WAITING FOR OWNER and parked D012 behind the main-bet question; the advisor caught it: Balthazar (near-clean, vias 59 v designer 723, 3 via opens) had 'nothing close was tried before', and via-cost tests E143/E331/E185 ran on other boards. Opened E560 instead.

**Why:** A "next target" in STATUS that is already closed is a false promise to the owner, and an idle open slot costs less than a duplicate experiment. The [human] line said "if you don't answer, the builder stays on finishing work", which became untrue once finishing ran out.

**How to apply:** Map each named target to its closing experiment (exp similar plus the autopsy JSON `list` field: net, class, width) before speccing. Check per lever (layers/time/finish) and per board, not just per stage-table line; near-clean boards first (a clean board outranks opens shaved off Aleste). Only if all are closed: stop the last experiment with its lesson, update every directive's plan that it carried (`directive read` needs both --reading and --plan), fix the [human] fallback sentence, and put WAITING FOR OWNER at the top of Now. A directive plan whose first step is an unrelated owner answer is parking. Related: [[plan-promised-measure-already-in-records]].
