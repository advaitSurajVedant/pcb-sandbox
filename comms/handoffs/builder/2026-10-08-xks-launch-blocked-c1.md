task: pcb-xks  status: IN PROGRESS (open, claimed)
Slot is free (v5-score finished exit 0). I created router/candidates/fr-keepout-v6-wip.json (id fr-keepout-v6-wip, same as v6 otherwise). gpu-run refused: router/ has uncommitted changes, so the driver must commit it first.
next: launch bare: tools/gpu-run v6-wip uv run python router/run_smoke.py router/candidates/fr-keepout-v6-wip.json smoke --skip-gate
Poll bare --status later; compare per board to v5 referee (<=0.03 drop, 0.05 on coldfire/video); then close pcb-xks. No router/ edits or local runs while it runs.
