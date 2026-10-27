import re
p = "router/fr_keepout/e140_take.py"
s = open(p).read()
s = s.replace('if arm == "N" or arm.startswith("K"):', 'if arm == "N" or arm[:1] in ("K", "M"):', 1)
s = s.replace('pct = float(arm[1:] or 25)', 'pct = float(arm[1:] or 25)   # K<pct> ranks by crossings; M<pct> (E153) by the one-layer model: lowest probability goes back first', 1)
s = s.replace('''            for n in sorted(score, key=lambda k_: -score[k_]):   # greedy by crossings; skip a net that would pass the cap''',
'''            order = sorted(score, key=lambda k_: -score[k_])
            if arm[0] == "M":   # E153: same share and same greedy cap, ranked by model probability (unscored nets last); every planned net is a candidate
                import os
                pr = json.load(open(os.environ["PCB_E149_P"]))
                st["M_unscored"] = sum(1 for n in items if n not in pr)
                order = sorted(items, key=lambda k_: (pr.get(k_, 1.0), -score.get(k_, 0)))
            for n in order:   # greedy; skip a net that would pass the cap''', 1)
open(p, "w").write(s)
p = "router/fr_keepout/__main__.py"
s = open(p).read()
s = s.replace('or take.startswith("K")) and plan_info', 'or take[:1] in ("K", "M")) and plan_info', 1)
open(p, "w").write(s)
p = "router/e143_launch.py"
s = open(p).read()
s = s.replace('''        "via120": {"PCB_E143_VIA": "120"},''', '''        "m15": {"PCB_E136": "1", "PCB_E138_ARM": "A", "PCB_E140_ARM": "M15"},  # E153: plan, take back lowest model probability to 15%
        "m72": {"PCB_E136": "1", "PCB_E138_ARM": "A", "PCB_E140_ARM": "M72"},
        "via120": {"PCB_E143_VIA": "120"},''', 1)
s = s.replace('if arm == "e149" or (', 'if arm in ("e149", "m15", "m72") or (', 1)
s = s.replace('''        env.update(PCB_E149_P=str(root / "runs/builder/e149" / ("p_" + name + ".json")),
                   PCB_E149_THR=''', '''        env.update(PCB_PLAN_MARGIN_MM="0") if arm[0] == "m" else None
        env.update(PCB_E149_P=str(root / "runs/builder/e149" / ("p_" + name + ".json")),
                   PCB_E149_THR=''', 1)
open(p, "w").write(s)
