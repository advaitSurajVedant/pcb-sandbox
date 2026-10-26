import json
s = dict(
    verdict="NO-GO as run; contention",
    per_board=dict(
        Aleste=dict(v40_arm=99, plan_arm=293, picked="v40", wall_s=7565, budget_s=4956, ref_v40=92),
        karabas=dict(v40_arm=22, plan_arm=106, picked="v40", wall_s=3241, budget_s=1857, ref_v40=19),
        ch120=dict(v40_arm=68, plan_arm=39, picked="plan", wall_s=1025, budget_s=747, ref_v40=61),
        PSLab=dict(v40_arm=136, plan_arm=23, picked="plan", wall_s=1030, budget_s=1017, ref_v40=63),
        ExG=dict(v40_arm=11, plan_arm=33, picked="v40", ref_v40=22),
    ),
    rule_b="v40 arm >10% over Referee v40 on karabas (+16%), 120ch (+11%), PSLab (+116%): contention. Next step: arms one after the other at half budget each.",
    rule_a="wall over budget on Aleste, karabas, 120ch, PSLab (by 13 s).",
    psl_plan_drc=dict(clearance=475, note="plan arm copper illegal; the 23 opens do not stand; partial gives 24 conns, 21 live, 5 dead, done=-2"),
)
json.dump(s, open("runs/builder/e148/s3.json", "w"), indent=1)
