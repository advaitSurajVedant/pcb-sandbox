from pathlib import Path
p = Path(__file__).resolve().parents[1] / "router/fr_keepout/__main__.py"
s = p.read_text()
a = '''    if os.environ.get("PCB_OWN_FINISHER") == "1" and Path(out).exists():   # E252'''
assert s.count(a) == 1
s = s.replace(a, '''    _after = os.environ.get("PCB_FINISHER_ORDER") == "after"   # E501: finisher runs after the last pass (as pre-checked), on a slice taken off the end of the last pass
    if os.environ.get("PCB_OWN_FINISHER") == "1" and Path(out).exists() and not _after:   # E252''')
b = '''t0 + budget_s - 3.0, extra_args'''
assert s.count(b) == 1
s = s.replace(b, '''t0 + budget_s - 3.0 - (_FIN_SLICE * budget_s if _after else 0.0), extra_args''')
c = '''        snaps.snap(out, "last_pass")
    return info
'''
assert s.count(c) == 1
s = s.replace(c, '''        snaps.snap(out, "last_pass")
    if os.environ.get("PCB_OWN_FINISHER") == "1" and _after and Path(out).exists():   # E501: the slice is 12% of the budget (the finisher used at most 66 s of 608 in s2)
        info["own_finisher"] = _own_finish(out, inp, budget_s, cap_s=_FIN_SLICE * budget_s)
        snaps.snap(out, "own_finisher")
    return info
''')
d = '''def _own_finish(out, inp, budget_s: float) -> dict:'''
s = s.replace(d, '''_FIN_SLICE = 0.12


def _own_finish(out, inp, budget_s: float, cap_s: float | None = None) -> dict:''')
e = '''budget_s=budget_s * float(os.environ.get("PCB_OWN_FINISHER_SHARE", "0.5")), opens'''
assert s.count(e) == 1
s = s.replace(e, '''budget_s=cap_s if cap_s is not None else budget_s * float(os.environ.get("PCB_OWN_FINISHER_SHARE", "0.5")), opens''')
p.write_text(s)
