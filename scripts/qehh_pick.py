import json, re, pathlib
R = pathlib.Path("runs/eval/fr-keepout@v37-e10-r1/dev-v2-rs2")
out = []
for l in open(R / "results.jsonl"):
    r = json.loads(l)
    b = r.get("board") or r.get("name")
    t = r.get("tiers") or {}
    if not t.get("clean_pass"):
        continue
    d = pathlib.Path("eval/suites/rs/dev-v2-rs2") / b / "input.kicad_dru"
    if not d.exists():
        continue
    n = len(re.findall(r"e10 wide", d.read_text()))
    out.append((n, b, r.get('runtime_s'), (r.get('metrics') or {}).get('pads')))
out.sort(reverse=True)
print(len(out), "clean;", sum(1 for o in out if o[0]), "with width rules")
for o in out[:14]:
    print(o)
