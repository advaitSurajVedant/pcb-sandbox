# Handoff: builder, pcb-5hdy (closed)

Measured per-net designer widths vs rule-set class (informational; no routing).
- Flagged wide-by-design nets (>=1.5x class and >=0.3 mm, nets >=5 mm): dev-v2 A=1, B=215 (25 of 56 boards); place-v2 A=0, B=141 (16 of 35).
- So the rule set knows almost none of it: it is hand-drawn width under the Default class (case B). Only new per-net constraints could tell the router. That is the lead's scoring question to ask the human.
- Router below class: 0 on every board, so no bug task.
- Inputs-only hand predictor of B: precision .16, recall .11 on the test half (sklearn not in pyproject, no regression). Weak; many flagged nets are generic Net-(Cx-PadN) plus GND/VCC/+5V/+3V3.
- Note: flag counts per net include short nets with 0.3 mm vs 0.2 mm classes; a stricter threshold would shrink B.
Files: scripts/net_width_table.py, data/features/net_widths/, registry/runs/2026-10-20-builder-net-widths.json, tests/test_net_width_table.py.
Next: nothing queued for builder; waiting on the human's answer to the STATUS question.
