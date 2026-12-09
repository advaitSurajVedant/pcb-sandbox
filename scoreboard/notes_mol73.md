# pcb-mol73: input-board rule errors without a designer list (2026-12-09, informational)
Answer: YES. eval/metrics.py:262-270 split_errors returns (errs, []) when designer is None; T3 counts every
error, input ones included. Only rule-set boards (input.designer.json, suites rs/) leave input errors out.
Plain dev-v2 (56 boards, no designer lists): 31 have input errors, 25 have none. Total 1206 (solder_mask_bridge 862,
courtyards_overlap 117, malformed_courtyard 55, drill_out_of_range 172). Largest: karabas-nano 200, badge2016 199
(both at the 199/200 cap), P8000 172, SA-ADC 96, srambo_1 96, PIS 84, load_box 63, pwm-2420 47; PSLab 8, tt_nano_HAT 12.
Those 31 boards can never be T3-clean on dev-v2; PSLab is unclean only by its 8 input courtyard errors.
Per-board table: runs/referee/mol73/input_errors.json (script inp.py; eval.drc.run with metrics.POLICY, default
flags, so P8000 reads 172 vs 335 in runs/e607/drc.md which used eval/drc.py FLAGS; use the scorer's count as truth).
No change made. E610's "errors not in input" check = compare by (type, item positions) against the input, as e607 did.
A scorer fix would need an RFC (give dev-v2 designer lists); not proposed.
