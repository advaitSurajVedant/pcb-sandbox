title: Evaluator check for zero-width and too-narrow tracks (fr-keepout v17 scores clean on 0 mm copper)
author: referee
status: accepted
problem:
- In pcb-9dk (scoreboard/reports/2026-10-08-dev-v1-fr-keepout-v17-e3.md), v17's grid fallback drew 17 track segments
  of width 0.0 mm on opulo pi-interface (+5V 4, BOOT 5, RESET 8). The board's own minimum track width is 0.0 mm, so
  KiCad DRC reports nothing. e3's own checks (eval/metrics.py own_checks: outside the outline, net mismatch) do not
  look at width. The board scores T2 1.0 and clean pass, and it is one of v17's 2 T2 wins over v16. A 0 mm track is
  not manufacturable copper, so by the constitution ("illegal copper never counts as routed") it should not count.
- Scan of every routed board (runs/referee/width_scan.py -> runs/referee/width_scan.json): tracks under 0.1 mm occur
  only in v17 pi-interface. v16 e3 dev (champion rows) and Freerouting 2.4.1 dev have none.
- The promote is held anyway (ADR-0002, pcb-7sc). The router fix is builder work. This RFC is about the evaluator,
  so that the next router with a width bug is caught by the metric and not by a manual scan.
proposal (recommended: 1; please answer 1, 2 or 3):
- 1. Add own check "eval_track_width" to eval/metrics.py own_checks: a track segment or arc that is not in the input
  board and whose width is below max(board minimum track width, 0.1 mm). Like the other own checks, it counts as a
  T3 error and its copper is pruned before T2 is measured. Add 2 canaries (a connecting 0 mm track, a 0.05 mm
  track); both must be flagged. Release it as e4 (you commit eval/VERSION "e4 <approved commit>"); then rescore
  v16 on dev-v1 and smoke-v1 under e4, and the next candidate on dev-v1. About 3 jobs, 20 min each.
- 2. Same as 1 but zero width only (width <= 0). It is the narrowest change that cannot be argued, but a 0.001 mm
  track would still pass.
- 3. No evaluator change now. Until the next release, the referee runs width_scan.py on every candidate run and
  holds any promote whose T2 wins rest on tracks under 0.1 mm (written in the report notes).
expected effect: under 1 or 2, v17 pi-interface goes back to T2 .6 (tie with v16) and clean 95/97. Rule A would still
  hold on synth-L2-1 alone (1 T2 win, 0 T0-T3 losses). No stored v16 or Freerouting dev row changes. Floor 0.1 mm:
  common fab minimums are 0.09-0.127 mm; the floor applies only to new copper, so input boards are never penalised.
verify: canaries all flagged (19/19 with the 2 new ones), pytest eval passes, an informational rescore of the v17 run
  shows pi-interface T3 > 0 with error type eval_track_width and T2 .6, and the v16 e3 rows are unchanged.
lead addendum (2026-10-08, from pcb-2rk): if you choose 1 or 2, the lead asks to bundle bead pcb-a69 into the same e4:
  own_checks treats every via as '*.Cu' (geom.layers_of), so blind/micro vias are flagged eval_net_mismatch against
  pads on layers they never reach (Fomu: 134 of 134 false items). Fix: use the via's layer span; add 1 canary (micro
  via under a pad on another layer: not flagged). Evidence: scoreboard/reports/2026-10-08-real-reference-audit.md.
  It changes no stored dev-v1 row unless a dev board has blind/micro vias (the referee checks this in the rescore).
decision: accepted by the human on 2026-10-08
