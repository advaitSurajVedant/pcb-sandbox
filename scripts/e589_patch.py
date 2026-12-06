p = "router/e589_launch.py"
s = open(p).read()
s = s.replace('def build_layout(board, arm, setting, targets, tdir_ref=None):',
              'def build_layout(board, arm, setting, targets, waive=None):')
s = s.replace('''        info["p0_reasons"] = [str(x)[:160] for x in r["reasons"][:4]]
''', '''        info["p0_reasons"] = [str(x)[:160] for x in r["reasons"][:4]]
        if waive and not info["p0"]:
            left = [str(x) for x in r["reasons"] if not re.match(waive, str(x))]
            info["waived"] = True
            info["waived_reasons"] = [str(x)[:160] for x in r["reasons"] if re.match(waive, str(x))]
            info["p0_other_reasons"] = [x[:160] for x in left[:4]]
            info["p0_strict"] = False
            info["p0"] = not left   # routable only if the waived rule was the only failure
''', 1)
s = s.replace('ap.add_argument("--boards", default="bobc,exg,120ch")', 'ap.add_argument("--boards", default="bobc,exg")')
s = s.replace('''        res["layouts"] += free + po + pd
''', '''        if key == "exg":   # E589 step 2: 6-part PIN-DES is blocked by the P0 pad-box rule; legal 3-part arms + waived 6-part tiebreak
            sub = ["U1", "U5", "U6"]
            d3 = [build_layout(board, "PIN-DES3", s_, {r: dt[r] for r in sub}) for s_ in sets]
            o3 = [build_layout(board, "PIN-OURS3", s_, {r: ours_t[s_][r] for r in sub}) for s_ in sets]
            w6 = [build_layout(board, "PIN-DES6W", s_, dt, waive=r"^U[789] overlaps P19 ") for s_ in sets]
            res["boards"][key]["des_nudged"] = {}
            pd = d3 + o3 + w6
        res["layouts"] += free + po + pd
''', 1)
s = s.replace('for arm in ARMS:\n            L =', 'for arm in sorted({x["arm"] for x in res["layouts"] if x["board"] == board}):\n            L =', 1)
open(p, "w").write(s)
