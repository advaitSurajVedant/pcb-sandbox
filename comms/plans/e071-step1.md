[E071 step 1 of 5] Can our router route the designers' own placements, and are our sections scattered? (informational)

Goal: decide if placing by blocks can pay. `python3 tools/lab.py exp show E071` has the idea and the stop rule.

Inputs: eval/suites/place-v2.json (35 boards; each has reference.kicad_pcb = the designer's placement, and
input.kicad_pcb). The bar run = joint-search-v5 on place-v2, e11, pin37 (19 of 35 clean); scripts/e070_crossings.py
already finds that run's placed boards, the reference files and the 16 unclean boards (runs/builder/e070/crossings.json)
-- reuse its loaders.

PART A (foreground, first): scripts/e071_sections.py -> runs/builder/e071/sections.json.
  Sections: the schematic sheet of each footprint (its sheet path / Sheetfile property) when the board has 2+ sheets;
  otherwise each part with 8+ pads plus the parts tied to it by 2+ nets (a part goes to the chip it shares most nets with).
  Per board and section: box area of its parts (ours, designer's) / board area. Per board: median of ours/designer.
  Print one JSON summary line; details to the file.

PART B (the main item): a routing job on the designers' placements of the 16 unclean boards.
  Router = the same router command the bar run used (pin37; take it from the placement candidate's file at its
  registration commit, `git show <commit>:router/candidates/<name>.json`), one run per board, the suite's time cap.
  Write scripts/e071_ref_route.py; start it with `tools/gpu-run e071-refroute uv run python scripts/e071_ref_route.py`
  as your FIRST job call (the sandbox cannot start Freerouting outside gpu-run). Per board write router end opens and,
  if the scorer runs in the job, the T3 clean flag (shorts, opens, DRC errors) to runs/builder/e071/refroute.json.
  Put the job id in this task's notes (bd update --append-notes). Do not wait for it.

Done when: sections.json exists with all 35 boards; the job is launched and its id noted; handoff says both.
The next step (step 2) reads the job.

Pre-ruled stop (the lead applies it at step 2): designer placement routes clean on fewer than 4 of the 16 -> stop
E071 (placement is not the gap: say so). Ours not more scattered (median ratio over 1.3) on at least 4 of the boards
the designer placement cleans -> stop. Else step 3 builds the block pass.
Budget: 1 builder step (code + launch). Numbers are informational; only the Referee scores.
