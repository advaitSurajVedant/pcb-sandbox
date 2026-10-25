from pathlib import Path
t = Path("router/e099_launch.py").read_text()


def sub(old, new):
    global t
    assert old in t, old[:40]
    t = t.replace(old, new)


sub('"""E099: fr-keepout-v49 with (arm on) and without (arm off) --time-shares, at',
    '"""E102: fr-keepout-v50 (arm on: --time-shares --progress-window) against plain v40 (arm off), at')
sub("usage: e099_launch.py", "usage: e102_launch.py")
sub("runs/builder/e099/dry", "runs/builder/e102/dry")
sub('else "runs/builder/e099")', 'else "runs/builder/e102")')
sub('    if arm == "off":\n        c = [x for x in c if x != SHARES]\n',
    '    if arm == "off":\n        c = [x for x in c if x != SHARES]\n    else:\n        c.append("--progress-window")\n')
sub('    res["stages"] = stages\n', '''    res["stages"] = stages
    imp = next((s for s in stages if s.get("stage") == "import"), None)
    if imp:
        res["opens_after_import"] = imp["opens"]
        res["connected_after_import"] = imp["opens"] - a["opens"]
''')
sub('"stages", len(r.get("stages", [])))', '"stages", len(r.get("stages", [])), "after_import", r.get("connected_after_import"))')
Path("router/e102_launch.py").write_text(t)
