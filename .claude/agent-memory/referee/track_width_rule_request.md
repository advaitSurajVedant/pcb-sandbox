---
name: track-width-rule-request
description: the human's track-width rule of 2026-10-13 - ACCEPTED (2A, 3C, 4C; letter 1 open, 1A without an answer); the limits table (pcb-bwt0), the release step 1 (pcb-n0h7: rulings, the 102-not-142 correction, hours, the plan S2 to S10), what step 2 (the patch) must check first
metadata:
  type: project
---

The human's rule of 2026-10-13 (no track narrower than the designer's; no neck) was filed as
comms/rfc/2026-10-13-track-width-rule.md (pcb-r4xs) and ACCEPTED the same day (commit fe238fa): 2A illegal copper,
3C no neck except where the designer's own net has one, 4C the designer's width for each connection written into each
suite board's rule file; hidden boards: yes, each comes with the designer's board. LETTER 1 came twice (1B, then 1A):
the lead takes 1A without an answer. Evaluator e7 and today's suites stay in force until the release is recorded.

**STATE 2026-10-13 14:40 (pcb-n0h7 step 1 done, bead in progress):** plan
scoreboard/reports/2026-10-13-track-width-release-plan.md (S2 patch only, S3 lead check + request, S4 apply +
RELEASES, S5 the four suites, S6 tree-rule successors, S7 hidden-test part, S8 floors and bars, S9 lines' bests, S10
the deferred beads pcb-3gda, pcb-c1ii, pcb-r7bm); RULING note on the bead (runs/referee/pcb-n0h7/note-ruling.md);
handoff 2026-10-13-pcb-n0h7-step1.md holds step 2's four checks. Names proposed: e8, <suite>-w1, h3. NEXT = step 2
(the PATCH ONLY) after the PLAN's word on points P1 to P8.

**Why:** the scorer under e7 knows only max(input min_track_width, 0.1 mm) (eval/metrics.py width_floor :224-231,
own_checks :234); the designer's widths are read nowhere in eval/. Most of the too-thin copper is the class width in
the project file being below what the designer drew, so the width has to reach the router's input.

**Rulings and facts of step 1 (do not derive again):**
- 102 boards stay, NOT 142: my limit table counted class widths only. The input's min_track_width is below the
  designer's board narrowest on 99 of 222 boards (dev-v1 6, dev-v2 41, place-v1 26, place-v2 26; above on 0); with
  the minimum written 120 change (7, 52, 31, 30), 102 stay (90 planted, 4, 3, 5). The 142 had gone to the human.
- Why the minimum is written: the pin reads it for its own floor (f5d8428 router/fr_keepout/keepout.py:116-129,
  197-204; __main__.py:83; stitch.py:177), KiCad's track_width check reads it, searches value with it (loop.py:37).
- Letter 1 = one constant: same file under 1A and 1B; 1A = today's width_floor unchanged; 1B = the net's class width
  in the INPUT project file. No fr-keepout code calls own_checks or width_floor (git grep at f5d8428, 4e90a05), so
  a later change needs no route: a one-constant evaluator release + scoring again.
- Stored rows: dev router versions NO (eval/jobs/aa_runs.py:119 restores router/ into the RELEASE worktree, so the
  router runs the release's eval); placement and search versions of the same commit MAY under five conditions, not
  used; floors and bars whole runs. This release: no composed rows.
- Stored hours (runs/referee/pcb-n0h7/hours.py, `--check`): everything 26.96; changing boards only 22.90 (18.35
  with class widths alone); needed 25.36 = floors and bars 10.50 + lines' bests 14.86. Dev rows: runtime_s; place
  rows: placer.wall_s + router.wall_s.
- Hidden test: the documented folder layout names no designer's board (eval/holdout.py:4, tools/holdout:7); a
  dev-pool folder holds ground_truth.json, no routed .kicad_pcb. The human must name the file and count the folders.
  tools/holdout counts only mode-run jobs in the month (line 73); an erroring run does not count (line 22).

**How to apply:**
- A count of "boards whose file changes" must cover EVERY key the generator will write: list the keys from the
  request's proposal lines before tabling, and say which keys a table leaves out in its first sentence.
- Limits table (pcb-bwt0, frozen): scoreboard/tools/track_width_limits.py --cfg runs/referee/pcb-bwt0/cfg.json
  --out runs/referee/pcb-bwt0 [--check]; limits.tsv (7455 nets, all join by pad) is the control of the generator.
  tasks_of(cfg) gives every suite board's input and project path with the hash check (import it, do not rebuild).
- Counter of routed boards: scoreboard/tools/track_width_readings.py --cfg <json> --out <dir> [--check] (cfg in
  runs/referee/pcb-r4xs/); rerun it as the control of the released rule (R1 must read 0 on the designers' boards).
- Designer boards (runs/fixtures/<id>/raw.kicad_pcb; dev-v2 id = name after "pcbench__") are often the old form
  ((module ...), unquoted nets): eval.geom reads neither; the generator needs its own reader. dev-v1's 7 real boards
  have no fixture (their designer board is the suite's reference.kicad_pcb); dev-v2's "reference" is false.
- New suites must COPY the old files and rewrite only input.kicad_pro: converted boards are not byte-reproducible.
- A count step: rules in the tool's docstring first, tests on made-up boards, one cfg, a controls script, a report
  generator with --check; a count added later goes into the summary only. Whole counts take seconds, no job needed.
- Test counts: `tools/q uv run python -m pytest -rs <path> | head -4` and `rg -n passed` on the newest runs/logs file.
