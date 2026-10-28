import re
p = "router/fr_keepout/e182_both.py"
s = open(p).read()
s = s.replace('ARMS = {"v40": {"PCB_WITH_RULES": "1"}, "plan"', 'ARMS = {"v40": {}, "plan"')
# start in own process group
s = s.replace('stdout=open(w / "log.json", "w"),\n        stderr=open(w / "err.log", "w"))',
              'stdout=open(w / "log.json", "w"),\n        stderr=open(w / "err.log", "w"), start_new_session=True)')
# key
i = s.index("    a = A.autopsy("); j = s.index("\n", s.index("return (o[", i))
s = s[:i] + "    return (o[\"T1_shorts\"], -float(o[\"T2_legal_completion\"] or 0.0), o[\"T3_drc_errors\"])" + s[j:]
s = s.replace("    import autopsy as A\n", "").replace('    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))\n', "")
i = s.index("    errs = o.get("); j = s.index("    return (o[\"T1")
s = s[:i] + s[j:]
open(p, "w").write(s)
