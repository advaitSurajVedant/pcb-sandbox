"""arm_table.py <run root> [arm ...]: one read table per arm and board, v40's row beside each board.
Layouts: <root>/<board>/routed.kicad_pcb (arm = root name) or <root>/<arm>/<board>/routed.kicad_pcb.
Uses runs/builder/e144/autopsy_patched.py (plane wire by stack position, net-level bundles).
Writes runs/builder/arm_table/<root name>.json (cached per routed file mtime); prints <= 20 lines."""
import sys, json, importlib.util, subprocess
from pathlib import Path
R = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("ap", R / "runs/builder/e144/autopsy_patched.py")
ap = importlib.util.module_from_spec(spec); sys.modules["ap"] = ap; spec.loader.exec_module(ap)
OUT = R / "runs/builder/arm_table"; OUT.mkdir(parents=True, exist_ok=True)
V40 = R / "runs/eval/fr-keepout@v40-e13-c1/dev-v2-rs2"


def shorts(routed):
    out = OUT / "drc" / (str(routed.resolve()).replace("/", "_") + ".json"); out.parent.mkdir(exist_ok=True)
    if not out.exists() or out.stat().st_mtime < routed.stat().st_mtime:
        subprocess.run([str(R / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-all", "-o", str(out), str(routed)],
                       capture_output=True, timeout=600)
    try:
        v = json.load(open(out)).get("violations", [])
    except Exception:
        return None
    return sum(1 for x in v if x.get("type") == "shorting_items")


def row(routed, inp, board):
    des = R / "runs/fixtures" / board.replace("pcbench__", "", 1) / "raw.kicad_pcb"
    a = ap.autopsy(routed, inp, des if des.exists() else None)
    vp = a.get("via_plan") or {}
    c = a["classes"]
    return {"board": board, "opens": a["opens"], "free": c["free"], "via": c["via"], "wires": c["wires"], "walled": c["walled"],
            "vias": a["vias"]["ours"], "des_vias": a["vias"].get("designer"), "needless": vp.get("needless_vias"),
            "des_needless": vp.get("designer_needless_vias"), "bundles_old": vp.get("bundles"),
            "bun_conn_old": vp.get("bundle_connections"), "bundle_one_layer_old": vp.get("bundle_one_layer"),
            "bundles_net": vp.get("bundles_net"), "bun_conn_net": vp.get("bundle_connections_net"),
            "bundle_one_layer_net": vp.get("bundle_one_layer_net"), "plane_layers": vp.get("plane_layers"),
            "plane_mm": vp.get("signal_mm_on_planes"), "shorts": shorts(Path(routed))}


def find(root, arms):
    found = {}
    for p in sorted(root.glob("*/routed.kicad_pcb")):
        found.setdefault(root.name, []).append(p.parent)
    for p in sorted(root.glob("*/*/routed.kicad_pcb")):
        found.setdefault(p.parent.parent.name, []).append(p.parent)
    return {k: v for k, v in found.items() if not arms or k in arms}


def main():
    root = Path(sys.argv[1]); arms = sys.argv[2:]
    res = {}
    cache = OUT / (root.name + ".json")
    old = json.load(open(cache)) if cache.exists() else {}
    for arm, dirs in find(root, arms).items():
        for d in dirs:
            r = d / "routed.kicad_pcb"; inp = d / "input.kicad_pcb"
            if not inp.exists():
                continue
            key = arm + "/" + d.name
            if key in old and old[key].get("mtime") == r.stat().st_mtime:
                res[key] = old[key]; continue
            x = row(r, inp, d.name); x["mtime"] = r.stat().st_mtime; res[key] = x
    for key in {k.split("/")[1] for k in res}:
        vr = V40 / key / "s0" / "routed.kicad_pcb"
        if vr.exists():
            k2 = "v40/" + key
            res[k2] = old.get(k2) or dict(row(vr, vr.parent / "input.kicad_pcb", key), mtime=vr.stat().st_mtime)
    cache.write_text(json.dumps(res, indent=1))
    print("arm/board | opens f/v/w/wl | vias(des) | needless(des) | bundle1L ours/des of kept (conns) | planeMm | shorts")
    for key in sorted(res, key=lambda k: (k.split("/")[1], k)):
        x = res[key]; b = x["bundle_one_layer_net"] or {}
        print("%s | %s %s/%s/%s/%s | %s(%s) | %s(%s) | %s/%s of %s (%s) old %s | %s | %s" % (
            key[:48], x["opens"], x["free"], x["via"], x["wires"], x["walled"], x["vias"], x["des_vias"], x["needless"],
            x["des_needless"], b.get("ours"), b.get("designer"), b.get("order_test"), x["bun_conn_net"], x["bundles_old"],
            x["plane_mm"], x["shorts"]))


main()
