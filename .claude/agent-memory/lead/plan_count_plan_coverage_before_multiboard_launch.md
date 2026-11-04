---
name: plan-count-plan-coverage-before-multiboard-launch
description: Before launching a per-board plan arm on more boards, count each board's planned segments; near-empty plans make the run a rerun of the parent (E329 trial 11-04)
metadata:
  type: feedback
---
I specced pcb-5to8d (movable trunks on karabas, P8000, PSLab) before the trial plans existed; they came out with 18 of 139, 1 and 0 segments, so the launch would only rerun v57. Closed it; E332 measures per-board bundle loss + plan coverage first.
E332 (11-04) found why: the lay itself covers >=50% of bundle wires on 7 of 8 boards; trunk_fix extract drops stub-only pieces (Control_20Board 36 laid -> 0 kept). Count coverage at BOTH the lay and the extract; E333 tests whole laid wires as movable copper.
**Why:** a launch holds the one builder slot for hours; an empty plan tests nothing.
**How to apply:** a multi-board arm's spec needs a done-when "plan has >= N% of bundle wires per board" before the launch bead; related [[plan-fixed-bundle-ceiling-per-board]].
