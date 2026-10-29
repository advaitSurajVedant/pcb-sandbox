"""E201 (default off, nothing imports it but its launcher): bundles first. Stage A: Freerouting routes ONLY the nets of the side-by-side
row groups E200's finder picks (router/escape/e200_ribbons.py, groups only; its wires are discarded), the other nets are plain obstacles
(their pads stay, no copper). Stage B: the routed board IS the full input plus those wires as ordinary tracks (import-ses on the full
board; the tracks are not locked, the DSN writes them as type route, not protect/fix), ready to be Router v40's input.
usage:
  python router/escape/e201_bundles_first.py prep  <input.kicad_pcb> <work_dir> [--budget S]   groups + stage A -> <work_dir>/bundles.kicad_pcb
  python router/escape/e201_bundles_first.py measure <input.kicad_pcb> <work_dir>               step1.json numbers
  python router/escape/e201_bundles_first.py stage-a <in> <out> <nets_file> <budget>           (internal: runs v40's first Freerouting pass)
The prep input must have its .kicad_pro/.kicad_dru beside it (the scorer's prepared input)."""
import json
import os
import shutil
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def sh(cmd, **kw):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, **kw)


def stage_a(inp, out, nets_file, budget):
    """In-process: Router v40's first-pass DSN prep + Freerouting + SES import + legalize, with only `nets_file` nets in the network."""
    os.environ["E201_NETS_FILE"] = str(nets_file)
    os.environ.setdefault("PCB_WITH_RULES", "1")
    from router.fr_keepout import __main__ as m, reroute
    m.MASK_CLEARANCE = True   # v40 flags that touch the first pass (--mask-clearance, --reroute-net-width)
    reroute.NET_WIDTH = True
    info = m._route(inp, out, float(budget), 0)
    print(json.dumps({k: info.get(k) for k in ("freerouting_exit", "fr_final", "output", "import", "job_timeout_s")}, default=str))


def groups(inp, work):
    """-> list of groups (each: nets list) from the E200 finder; its ribbon board is thrown away."""
    r = sh(["/usr/bin/python3", "router/escape/e200_ribbons.py", str(inp), str(work / "_ribbons_discard.kicad_pcb"), str(work / "groups.json")])
    if r.returncode:
        raise SystemExit("finder: " + r.stderr[-300:])
    d = json.loads((work / "groups.json").read_text())
    (work / "_ribbons_discard.kicad_pcb").unlink(missing_ok=True)
    gs = [g for row in d["rows"] for g in row["groups"] if g.get("laid")]
    return gs, d["nets"]


def prep(inp, work, budget):
    inp, work = Path(inp).resolve(), Path(work).resolve()
    work.mkdir(parents=True, exist_ok=True)
    gs, nets = groups(inp, work)
    (work / "nets.txt").write_text("\n".join(nets) + "\n")
    out = work / "bundles.kicad_pcb"
    for ext in (".kicad_pro", ".kicad_dru"):
        if inp.with_suffix(ext).exists():
            shutil.copyfile(inp.with_suffix(ext), out.with_suffix(ext))
    t0 = time.monotonic()
    r = sh([sys.executable if False else "uv", "run", "python", "router/escape/e201_bundles_first.py", "stage-a", str(inp), str(out),
            str(work / "nets.txt"), str(budget)], timeout=budget + 120)
    (work / "stage_a.log").write_text(r.stdout + "\n" + r.stderr[-3000:])
    return dict(groups=len(gs), nets=len(nets), seconds=round(time.monotonic() - t0, 1), exit=r.returncode, out_exists=out.exists())


def measure(inp, work):
    inp, work = Path(inp).resolve(), Path(work).resolve()
    import importlib.util
    sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
    au = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(au)
    out = work / "bundles.kicad_pcb"
    gs = json.loads((work / "groups.json").read_text())
    groups_ = [g for row in gs["rows"] for g in row["groups"] if g.get("laid")]
    b = au.parse_board(str(out))
    nets = [n for n in b["nets"]]
    wired = {}
    layers, vias = {}, Counter()
    length = Counter()
    import math
    for t in b["tracks"]:
        nm = b["nets"][t[6]]
        layers.setdefault(nm, set()).add(t[5])
        length[nm] += math.hypot(t[2] - t[0], t[3] - t[1])
    for a in b["arcs"]:
        layers.setdefault(b["nets"][a[2]], set()).add(a[0])
    vxy = []
    for v in b["vias"]:
        vias[b["nets"][v[4]]] += 1
        vxy.append((v[0], v[1], b["nets"][v[4]]))
    one = au._one_layer_nets(b)
    # open connections of the group nets (autopsy of the board against the input)
    a = sh(["uv", "run", "python", "tools/autopsy.py", "board", str(out), "--input", str(inp), "--json", str(work / "autopsy.json")])
    try:
        ao = json.loads((work / "autopsy.json").read_text())
        open_nets = Counter()
        for o in ao["list"]:
            open_nets[o.get("net")] += 1
    except Exception as e:  # noqa: BLE001
        ao, open_nets = {}, Counter()
        wired["autopsy_error"] = repr(e)[:120]
    gnets = {n for g in groups_ for n in g["nets"]}
    # pins of long rows: pad positions of group-net pads, vias within 1 mm of one
    padxy = [(p[0], p[1]) for p in b["pads"] if len(p) > 7 and b["nets"][p[7]] in gnets]
    near = sum(1 for x, y, n in vxy if n in gnets and any(math.hypot(x - px, y - py) <= 1.0 for px, py in padxy))
    routed_nets = sum(1 for n in gnets if n in layers)
    complete = sum(1 for n in gnets if n in layers and not open_nets.get(n))
    strict = sum(1 for g in groups_ if all(n in one for n in g["nets"]))
    loose = sum(1 for g in groups_ if sum(1 for n in g["nets"] if n in one) * 4 >= 3 * len(g["nets"]))
    # DRC
    d = sh([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output", str(work / "drc.json"), str(out)], timeout=900)
    drc = Counter(v["type"] for v in json.loads((work / "drc.json").read_text())["violations"]) if (work / "drc.json").exists() else None
    din = work / "drc_input.json"
    d2 = sh([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output", str(din), str(inp)], timeout=900)
    drc_in = Counter(v["type"] for v in json.loads(din.read_text())["violations"]) if din.exists() else None
    # DSN of the merged board: wire types
    dsn = work / "merged.dsn"
    from eval import kicad_py
    kicad_py.run("export-dsn", out, dsn)
    txt = dsn.read_text()
    wtypes = dict(Counter(__import__("re").findall(r"\(type (\w+)\)", txt)))
    res = dict(group_nets=len(gnets), groups=len(groups_), group_nets_with_wire=routed_nets, group_nets_complete=complete,
               groups_side_by_side_strict=strict, groups_side_by_side_75pct=loose, designer_groups=26, e200_ribbons_groups=19,
               vias_on_group_nets=sum(vias[n] for n in gnets), vias_within_1mm_of_group_pin=near,
               length_mm_group_nets=round(sum(length[n] for n in gnets), 1), drc_merged=dict(drc or {}), drc_input=dict(drc_in or {}),
               dsn_wire_types=wtypes, dsn_has_protect_or_fix=bool(wtypes.get("protect") or wtypes.get("fix")),
               opens_on_board=ao.get("opens"), locked_tracks_in_pcb=__import__("re").findall(r"\(locked", out.read_text()).__len__())
    (work / "step1.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "stage-a":
        stage_a(*a[1:5])
    elif a[0] == "prep":
        bud = float(a[a.index("--budget") + 1]) if "--budget" in a else 500.0
        print(json.dumps(prep(a[1], a[2], bud)))
    elif a[0] == "measure":
        measure(a[1], a[2])
