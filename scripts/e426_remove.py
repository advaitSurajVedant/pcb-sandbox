"""E426: for each non-designer pour in runs/builder/e426/pours.json, delete that zone alone from the routed board and
re-run the autopsy; count other-net opens that change class to free/via (a path exists) or vanish.
usage: python3 scripts/e426_remove.py [board-substring] -> runs/builder/e426/remove.json"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
import importlib.util
sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
A = importlib.util.module_from_spec(sp)
sys.modules["autopsy"] = A
sp.loader.exec_module(A)
AD = ROOT / "runs/autopsy/fr-keepout@v63-e14-c3/dev-v2-rs2"


def blocks(text, head):
    i = 0
    while True:
        i = text.find(head, i)
        if i < 0:
            return
        d, j = 0, i
        while True:
            c = text[j]
            if c == "(":
                d += 1
            elif c == ")":
                d -= 1
                if d == 0:
                    break
            elif c == '"':
                j = text.index('"', j + 1)
            j += 1
        yield i, j + 1
        i = j + 1


def remove_zone(text, net, layer):
    out, n = text, 0
    for s, e in reversed(list(blocks(text, "(zone"))):
        z = text[s:e]
        m = re.search(r'\(net_name "((?:[^"\\]|\\.)*)"\)', z)
        ly = re.search(r'\(layers? "([^"]+)"', z)
        if m and ly and m.group(1).replace('\\"', '"') == net and ly.group(1) == layer:
            out = out[:s] + out[e:]
            n += 1
    return out, n


def key(o):
    return (o["net"], tuple(o["a"]), tuple(o["b"]))


rows = json.load(open(ROOT / "runs/builder/e426/pours.json"))
want = sys.argv[1] if len(sys.argv) > 1 else ""
res = []
for r in rows:
    if r["designer_zone"] or want not in r["board"]:
        continue
    a = json.load(open(AD / f"pcbench__{r['board']}.json"))
    src = ROOT / a["routed"]
    text, n = remove_zone(src.read_text(), r["net"], r["layer"])
    tmp = ROOT / f"runs/builder/e426/rm_{r['board'][:20]}_{len(res)}.kicad_pcb"
    tmp.write_text(text)
    for ext in (".kicad_pro", ".kicad_dru"):
        s = (ROOT / a["input"]).with_suffix(ext)
        if s.exists():
            tmp.with_suffix(ext).write_text(s.read_text())
    base = {key(o): o for o in a["list"]}
    after = A.autopsy(str(tmp), str(ROOT / a["input"]), a["designer"], kicad=True)
    aft = {key(o): o for o in after["list"]}
    others = [k for k in base if k[0] != r["net"]]
    gone = [k for k in others if k not in aft]
    freed = [k for k in others if k in aft and aft[k]["class"] in ("free", "via") and base[k]["class"] not in ("free", "via")]
    own_new = sum(1 for k in aft if k[0] == r["net"] and k not in base)
    res.append({"board": r["board"], "net": r["net"], "layer": r["layer"], "removed_blocks": n, "opens_before": len(base),
                "opens_after": len(aft), "other_net_gone": len(gone), "other_net_freed": len(freed),
                "own_net_new_opens": own_new, "classes_before": sorted({base[k]["class"] for k in others}),
                "gone": [list(k[0:1]) + list(k[1]) for k in gone], "freed": [k[0] for k in freed]})
    print(res[-1]["board"][:20], r["net"][:16], r["layer"], n, "gone", len(gone), "freed", len(freed), "own_new", own_new, flush=True)
    json.dump(res, open(ROOT / "runs/builder/e426/remove.json", "w"), indent=1)
    tmp.unlink()
