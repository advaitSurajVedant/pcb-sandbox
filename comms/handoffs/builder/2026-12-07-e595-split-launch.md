# Handoff: e595-split job launched (29 layouts)
- Job: e595-split-20261207-052356 (poll `tools/gpu-run --status e595-split-20261207-052356`). Rows -> runs/e595/rows.jsonl, routed boards in runs/e595/out/<board>/<arm>-<setting>/.
- Plan: runs/e595/plan.json via scripts/e595_release.py: 29 routed (cb2 6, nav 9, vga 5, avr 9). The 7 no-vote layouts have route=false.
- Hash check: sha256 of each routed placed.kicad_pcb is in plan.json; `python3 scripts/e595_release.py --verify` gave mismatch [] at launch. Run it again after the job. The launcher never re-places.
- Placer argv: launcher uses `router.place.placer in fixed out --budget-s 120 --channel 1|0.7 --spread 2|0 --copper-contact`. router/candidates/placement.json has `--budget-s {budget_s} --channel 1 --spread 2 --copper-contact`. They match; only the setting variants (spread0, ch0.7) and the budget value differ.
- Dry run NOT done: route_one takes its budget from the v10 row (600-678 s) and has no short mode, and I was not to change the router code. Import check passed. The job started and made runs/e595/out/clock_cb2.
- ETA: the launcher is serial. Budgets sum to 5.1 h worst case (29 x 600-678 s). Rows that stop early shorten it. The strategy's 2.5 h estimate looks low.
- Not done: no placer or router code changed. scripts/e595_release.py is new (uncommitted).
- Next: pcb-bmzeq (write-only).
