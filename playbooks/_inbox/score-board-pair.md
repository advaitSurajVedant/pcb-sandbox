---
name: score-board-pair
description: Score one routed board against its input with eval.metrics (T0..T5) after the canary gate passes; read flags and detail correctly.
roles: [referee, builder]
created: 2026-10-07
verified_by: [pcb-cjx]
---
## When to use
- [score-board-pair-1] (+0/-0) You have an input board (unrouted, with its .kicad_pro next to it) and a routed board and need its tier vector. Not for suite-level comparisons (eval/compare.py, PROTOCOL.md §5) and never on test-set boards.

## Steps
- [score-board-pair-2] (+0/-0) Canary gate first, every evaluation session: `tools/q uv run python -m eval.run_canaries` -> must print `"flagged": N, "total": N` and `"false_positives": []` (about 40 s). If not, stop: no report.
- [score-board-pair-3] (+0/-0) Score: `uv run python -m eval.metrics <input.kicad_pcb> <routed.kicad_pcb> [runtime_s|-] [reference.kicad_pcb]` -> one JSON line. In code: `metrics.tiers(input, routed, runtime_s=..., reference=...)`.
- [score-board-pair-4] (+0/-0) Read `flags` first (T0 T1 T2 T3 copy error); `clean_pass` true only if none of T0..T3 fired. Reasons live in `detail`: `integrity.first_diffs`, `error_types`, `own_checks`, `required`, `unconnected_legal`, `deleted_copper`, `capped_types`.

## Verify
- [score-board-pair-5] (+0/-0) Sanity: the routed source scored against its own stripped copy is clean, e.g. eval/tests/test_metrics.py::test_original_is_clean_pass (`tools/q uv run pytest -q eval/tests/test_metrics.py`).

## Pitfalls
- [score-board-pair-6] (+0/-0) Never run DRC without `rules_from=input` and `severity_overrides=metrics.POLICY`: a routed board's own .kicad_pro can ignore shorts, and an input can ignore unconnected items.
- [score-board-pair-7] (+0/-0) Raw kicad-cli counts are capped (199 per violation type, 499 unconnected): use metrics.unconnected(), not drc.run()["unconnected"], on big boards.
- [score-board-pair-8] (+0/-0) `error` in flags means T1..T5 are None (worst), never "clean"; check `detail.error`.
- [score-board-pair-9] (+0/-0) Scripts outside the package need `PYTHONPATH=.` (or `uv run python -m eval...` from the repo root).
- [score-board-pair-10] (+0/-0) Before calling tiers on a router output, copy the input's .kicad_pro, .kicad_dru (and neck file) next to routed.kicad_pcb as routed.* when the router wrote none, as eval/run_suite.py does (PROJECT_EXTS). Without it T0 fails on every board: `integrity.first_diffs` = `rules/.kicad_dru missing in routed` (grouping job ldt0-step6, 2026-10-21: "0 clean of 14", 11 really 0 opens 0 errors).
