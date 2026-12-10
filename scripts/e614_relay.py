"""E614: Freerouting (gridless) re-lays ONE net of a stored routed board; every other wire fixed, vias forbidden.

uv run python scripts/e614_relay.py <board-substring> <net> [--job 60]   -> prints one JSON line, work in runs/e614/work/
Whole board is written (no window clip). The no-via rule: a (via_keepout) rect over the whole board on every layer in the
DSN. Other nets stay in the DSN as type protect (kept nets only are routed). found = the net has no open connection after.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
os.environ.setdefault("BUNDLE_REFILL", "1")
if "--nofix" not in sys.argv:
    os.environ["E139_MODE"] = "fix"   # other nets stay in the DSN network as (type fix)
sys.path.append("/usr/lib/python3/dist-packages")
import pcbnew  # noqa: E402
import e139_relay as R  # noqa: E402
import e611_legs as E  # noqa: E402
import e385_fix  # noqa: E402
import section_route as SR  # noqa: E402
from eval import kicad_py, sexpr  # noqa: E402
from eval.baselines import freerouting as base  # noqa: E402
from router.bundle_finish import finish as F  # noqa: E402
from router.fr_keepout import keepout, rules  # noqa: E402

OUT = ROOT / "runs/e614"
(OUT / "work").mkdir(parents=True, exist_ok=True)
TIMES = OUT / "fr_times.txt"
_BASE = {}


def via_ban(text):
    i = text.index("(structure")
    j = text.index("(boundary", i)
    layers = re.findall(r'\(layer\s+("[^"]+"|[^\s()]+)\s*\n\s*\(type signal', text[i:j])
    big = 400000
    ks = "".join(f'\n    (via_keepout "" (rect {l} {-big} {-big} {big} {big}))' for l in layers)
    return text[:j] + ks + "\n    " + text[j:], len(layers)


def other_hash(path, net):
    b = pcbnew.LoadBoard(str(path))
    items = []
    for t in b.GetTracks():
        if t.GetNetname() == net:
            continue
        s, e = t.GetStart(), t.GetEnd()
        items.append((t.GetClass(), t.GetNetname(), t.GetLayer(), s.x, s.y, e.x, e.y, t.GetWidth()))
    items.sort()
    return hashlib.sha1(repr(items).encode()).hexdigest()[:12]


def net_stats(path, net):
    b = pcbnew.LoadBoard(str(path))
    vias, lay, n = 0, set(), 0
    for t in b.GetTracks():
        if t.GetNetname() != net:
            continue
        if t.GetClass() == "PCB_VIA":
            vias += 1
        else:
            lay.add(b.GetLayerName(t.GetLayer())); n += 1
    return vias, sorted(lay), n


def relay_net(routed, inp, net, work, job_s=60, base_cache=None):
    work = Path(work); work.mkdir(parents=True, exist_ok=True)
    routed, inp = Path(routed), Path(inp)
    res = {"net": net}
    base_b = work / "base.kicad_pcb"
    shutil.copyfile(routed, base_b); F._sidecars(routed, base_b)
    if base_cache is None:
        base_cache = _BASE.get(str(routed))
    if base_cache is None:
        F.refill(base_b)
        bd = F.drc(base_b)
        base_cache = _BASE[str(routed)] = (F.vkeys(bd), SR.open_by_net(bd))
    bk, bopen = base_cache
    lifted = work / "lifted.kicad_pcb"
    own = "--own" in sys.argv
    if own:   # own path back: the net's stored wires stay in, type route (not fixed)
        shutil.copyfile(base_b, lifted); F._sidecars(base_b, lifted); res["lifted_items"] = 0
    else:
        res["lifted_items"] = R.lift(base_b, lifted, [net])
    tree = sexpr.parse_file(inp)
    minima = keepout.board_minima(inp.with_suffix(".kicad_pro"))
    dsn, ses = work / "r.dsn", work / "r.ses"
    kicad_py.run("export-dsn", lifted, dsn)
    text, _ = keepout.strip_permissive_keepouts(dsn.read_text(), keepout.permissive_zone_polygons(tree))
    text, _ = keepout.power_layers_to_signal(text)
    text = text.replace("(type route)", "(type protect)")
    if own:
        q = '"' + net + '"'
        text = re.sub(r"(\((?:wire|via)\b[^\n]*?\(net (?:" + re.escape(q) + "|" + re.escape(net) + r")\)\(type )protect",
                      r"\1route", text)
        res["own_route_items"] = len(re.findall(r"\(net (?:" + re.escape(q) + "|" + re.escape(net) + r")\)\(type route\)", text))
    text = keepout.clamp_dsn(keepout.patch_dsn(text, keepout.netless_items(tree)), minima)
    text = keepout.inflate_edge_keepouts(text, minima.get("min_copper_edge_clearance", 0))[0]
    text = rules.apply_board_rules(text, tree, minima)[0]
    text, res["dropped_nets"] = R.keep_nets(text, {net})
    text, res["wiring_fix"] = e385_fix.fix_wiring(text)
    if "--keeppins" not in sys.argv:
        # other nets stay as fixed wires but have nothing left to route: drop their pins clause
        text = re.sub(r"(\(net (?:\"[^\"]*\"|[^\s()]+) \(type fix\))\s*\(pins[^)]*\)", r"\1", text)
    if "--classban" in sys.argv:
        # the one net gets its own class whose circuit lists no usable via padstack
        q = '"' + net + '"'
        for nm in (q, net):
            if (" " + nm + " ") in text[text.index("(class kicad_default"):]:
                text = text[:text.index("(class kicad_default")] + text[text.index("(class kicad_default"):].replace(
                    " " + nm + " ", " ", 1)
                break
        c0 = text.index("(class kicad_default")
        j = text.index("\n  )\n  (wiring", c0)
        r0 = text.index("(rule", c0)
        d, r1 = 0, r0
        for r1 in range(r0, j):   # the default class's own rule block, copied (width, clearances)
            d += text[r1] == "("
            d -= text[r1] == ")"
            if d == 0:
                break
        rule = text[r0:r1 + 1]
        text = text[:j] + f'\n    (class novia {q}\n      (circuit\n        (use_via "NOVIA")\n      )\n      {rule}\n    )' + text[j:]
    elif "--noban" not in sys.argv:
        text, _ = via_ban(text)
    dsn.write_text(text)
    res["rule_line"] = next((l.strip() for l in text.splitlines() if "via_keepout" in l), "none")
    if ses.exists():
        ses.unlink()
    cmd = [str(base.FREEROUTING), "-de", str(dsn), "-do", str(ses), "-mt", "1",
           f"--router.job_timeout={base._hms(job_s)}", "--router.fanout.enabled=false"]
    t0 = time.time()
    with open(work / "fr.log", "w") as lf:
        try:
            subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT, timeout=job_s + 30, cwd=work)
        except subprocess.TimeoutExpired:
            res["killed"] = True
    t1 = time.time()
    with open(TIMES, "a") as f:
        f.write(f"{time.strftime('%H:%M:%S', time.localtime(t0))} {time.strftime('%H:%M:%S', time.localtime(t1))} "
                f"{routed.parent.name[:40]} {net}\n")
    res["fr_s"] = round(t1 - t0, 1)
    lg = (work / "fr.log").read_text(errors="replace")
    sc = re.findall(r"final score: [\d.]+ \((\d+) unrouted and (\d+) violations", lg)
    res["fr_unrouted_violations"] = sc[-1] if sc else None
    st = re.findall(r"started with (\d+) unrouted", lg)
    res["fr_start_unrouted"] = st[0] if st else None
    if not (ses.exists() and ses.stat().st_size > 0):
        res["error"] = "no session"
        return res
    txt, _ = keepout.clamp_ses(ses.read_text(), minima["min_track_width"])
    txt, _ = keepout.widen_ses_to_class(txt, dsn.read_text())
    ses.write_text(txt)
    imp = work / "imp.kicad_pcb"
    kicad_py.run("import-ses", inp, ses, imp)
    F._sidecars(inp, imp)
    out = work / "out.kicad_pcb"
    SR.merge(lifted, imp, {net}, out)
    F.refill(out)
    res["vias"], res["layers"], res["tracks"] = net_stats(out, net)
    dd = F.drc(out)
    op = SR.open_by_net(dd)
    res["open_after"] = op.get(net, 0)
    res["open_before"] = bopen.get(net, 0)
    res["found"] = res["open_after"] <= res["open_before"] and res["tracks"] > 0
    res["new_drc"] = F.vdelta(F.vkeys(dd), bk)
    res["drc_pass"] = res["found"] and not res["new_drc"] and sum(op.values()) <= sum(bopen.values())
    res["hash_before"], res["hash_after"] = other_hash(base_b, net), other_hash(out, net)
    return res


if __name__ == "__main__":
    sub, net = sys.argv[1], sys.argv[2]
    job = int(sys.argv[sys.argv.index("--job") + 1]) if "--job" in sys.argv else 60
    for name, r, i, d in E.boards():
        if sub in name:
            w = OUT / "work" / (sub + "_" + re.sub(r"\W", "_", net))
            print(json.dumps(relay_net(r, i, net, w, job)))
            break
