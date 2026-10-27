# pcb-dn0e closed: v41 registered
fr-keepout-v41 (parent fr-keepout-v40, E169) is waiting for the Referee (pcb-3zp4). Only change: keepout.widen_ses_to_class -> widen_gap.widen_necked (legacy=True keeps v40). tests/test_widen_gap.py passes.
Boards it should change (wires widened under v40): wavegen 42, ExG 29, flypi 6, Balthazar 5, beast-phat 4, PSLab 1, deskbot 1.
Pre-rule is in pcb-3zp4: wavegen stays clean, ExG under 19 opens and no short, P8000 not worse.
Next: pcb-wghm (E167). router/e169_full.py unused (left as is).
