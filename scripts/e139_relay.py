"""E139: Freerouting as the re-lay engine. Lift the wires of a net set from a routed board, export with every other
wire fixed (type protect), run Freerouting (frozen settings, short clock) and import. Sanity: put back E137's windows.
usage: e139_relay.py <short> [max_windows] [job_s] -> runs/builder/e139/<short>.json (one row per window)
Library: relay(routed, input_board, nets, work, job_s) -> (out_board, info)."""
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
import pcbnew  # noqa: E402
from eval import kicad_py, sexpr  # noqa: E402
from eval.baselines import freerouting as base  # noqa: E402
from router.bundle_finish import finish as F  # noqa: E402
from router.fr_keepout import keepout, rules  # noqa: E402

IDS = {"PSLab": "pcbench__kitspace_PSLab", "karabas-nano": "pcbench__karabas-nano_karabas-nano-revB",
       "P8000": "pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator"}
O = ROOT / "runs/builder/e139"


def lift(routed, dst, nets):
    b = pcbnew.LoadBoard(str(routed))
    ns = set(nets)
    n = 0
    for t in list(b.GetTracks()):
        if t.GetNetname() in ns:
            b.RemoveNative(t)
            n += 1
    pcbnew.SaveBoard(str(dst), b)
    F._sidecars(routed, dst)
    return n


def keep_nets(text, keep):
    """Drop every (net ...) block of the network section whose net is not in `keep`: Freerouting then routes only
    the kept nets; the other nets' wires (protected) and pads stay as obstacles. Returns (text, dropped)."""
    import re
    i = text.index("(network")
    j = i
    depth = 0
    for j in range(i, len(text)):
        depth += text[j] == "("
        depth -= text[j] == ")"
        if depth == 0:
            break
    sec = text[i:j + 1]
    out, k, dropped = [], 0, 0
    for m in re.finditer(r'\n(\s*)\(net ("[^"]*"|\S+)', sec):
        s = m.start() + 1 + len(m.group(1))
        if s < k:
            continue
        name = m.group(2).strip('"')
        d, e = 0, s
        for e in range(s, len(sec)):
            d += sec[e] == "("
            d -= sec[e] == ")"
            if d == 0:
                break
        if name not in keep and os.environ.get("E139_MODE") == "fix":
            out.append(sec[k:m.end()] + " (type fix)")
            k = m.end()
            dropped += 1
        elif name not in keep:
            out.append(sec[k:m.start() + 1])
            k = e + 1
            if k < len(sec) and sec[k] == "\n":
                k += 1
            dropped += 1
    out.append(sec[k:])
    return text[:i] + "".join(out) + text[j + 1:], dropped


def relay(routed, input_board, nets, work, job_s=60, threads=None, only=True):
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    info = {"nets": len(nets)}
    t0 = time.monotonic()
    lifted = work / "lifted.kicad_pcb"
    info["lifted_items"] = lift(routed, lifted, nets)
    inp = Path(input_board)
    tree = sexpr.parse_file(inp)
    minima = keepout.board_minima(inp.with_suffix(".kicad_pro"))
    dsn, ses = work / "r.dsn", work / "r.ses"
    kicad_py.run("export-dsn", lifted, dsn)
    text, _ = keepout.strip_permissive_keepouts(dsn.read_text(), keepout.permissive_zone_polygons(tree))
    text, _ = keepout.power_layers_to_signal(text)
    text = text.replace("(type route)", "(type protect)")
    text = keepout.clamp_dsn(keepout.patch_dsn(text, keepout.netless_items(tree)), minima)
    text = keepout.inflate_edge_keepouts(text, minima.get("min_copper_edge_clearance", 0))[0]
    text = rules.apply_board_rules(text, tree, minima)[0]
    if only:
        text, info["dropped_nets"] = keep_nets(text, set(nets))
    dsn.write_text(text)
    cmd = [str(base.FREEROUTING), "-de", str(dsn), "-do", str(ses), "-mt", str(threads or base.THREADS),
           f"--router.job_timeout={base._hms(int(job_s))}", "--router.fanout.enabled=false"]
    with open(work / "fr.log", "w") as lf:
        try:
            subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT, timeout=job_s + 30, cwd=work)
        except subprocess.TimeoutExpired:
            info["killed"] = True
    if not (ses.exists() and ses.stat().st_size > 0):
        info["error"] = "no session"
        return None, info
    txt, _ = keepout.clamp_ses(ses.read_text(), minima["min_track_width"])
    txt, _ = keepout.widen_ses_to_class(txt, dsn.read_text())
    ses.write_text(txt)
    out = work / "out.kicad_pcb"
    kicad_py.run("import-ses", inp, ses, out)
    F._sidecars(input_board, out)
    F.refill(out)
    info["s"] = round(time.monotonic() - t0, 1)
    return out, info


def main(short, maxwin=99, job_s=60):
    os.environ.setdefault("BUNDLE_REFILL", "1")
    O.mkdir(parents=True, exist_ok=True)
    e137 = json.load(open(ROOT / f"runs/builder/e137/{short}.json"))
    basef = ROOT / f"runs/builder/e137/{short}.base.kicad_pcb"
    inp = ROOT / "data/boards" / IDS[short] / "input.kicad_pcb"
    bd = F.drc(basef)
    bk, bopen = F.vkeys(bd), {}
    for n, *_ in F.opens(bd) or []:
        bopen[n] = bopen.get(n, 0) + 1
    rows = []
    for i, r in enumerate(e137["rows"][:maxwin]):
        win = r["win"]
        w = O / short / f"w{i}"
        out, info = relay(basef, inp, win, w, job_s)
        row = dict(i=i, net=r["net"], **info)
        if out:
            d = F.drc(out)
            op = {}
            for n, *_ in F.opens(d) or []:
                op[n] = op.get(n, 0) + 1
            row["open_win"] = {n: op[n] - bopen.get(n, 0) for n in win if op.get(n, 0) > bopen.get(n, 0)}
            row["whole"] = not row["open_win"]
            row["new_drc"] = F.vdelta(F.vkeys(d), bk)
            row["unconnected_all"] = F.counts(d)[1]
            row["open_net_done"] = op.get(r["net"], 0) == 0
        rows.append(row)
        print(json.dumps({k: v for k, v in row.items() if k in ("i", "whole", "new_drc", "s")}), flush=True)
        json.dump(rows, open(O / f"{short}.part.json", "w"))
    out = dict(board=short, windows=len(rows), whole=sum(1 for x in rows if x.get("whole")),
               clean=sum(1 for x in rows if x.get("whole") and not x.get("new_drc")),
               base_unconnected=F.counts(bd)[1], job_s=job_s, rows=rows)
    json.dump(out, open(O / f"{short}.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}))


if __name__ == "__main__":
    if len(sys.argv) > 4:
        os.environ["E139_MODE"] = sys.argv[4]
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 99, int(sys.argv[3]) if len(sys.argv) > 3 else 60)
