"""pcb-psb7 [measure]: does the fixed router neck down by itself once the 64 pads of the lqfp part read 0.29 mm wide?
Informational. No version, no line. usage: riser_neck_route.py prepare | control | route [--tag T] [--seed N]
pcb-rfyc: a tagged route writes in-<T>/, out-<T>/, result-<T>.json; no tag = the files of route 1.
Output folder runs/builder/riser-neck-route/ (in/, out/, control.json, result.json).
"""
from __future__ import annotations

import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, os.getcwd())
sys.path.insert(0, str(Path(__file__).resolve().parent))
import screen_width_riser as sw  # noqa: E402

OUT = Path("runs/builder/riser-neck-route")
IN, OUTB = OUT / "in", OUT / "out"
LIB = "CRF1:lqfp64_pad_mod_hand"
OLD, NEW = "0.3", "0.29"
_SZ = re.compile(r"\(size ([^\s()]+) ([^\s()]+)\)")


def _span(text: str) -> tuple[int, int]:
    a = text.index(f'(footprint "{LIB}"')
    assert text.count(f'(footprint "{LIB}"') == 1
    d, j, q = 0, a, False
    while True:
        ch = text[j]
        if ch == '"':
            q = not q
        elif not q:
            d += {"(": 1, ")": -1}.get(ch, 0)
        j += 1
        if d == 0 and not q and j > a + 1:
            return a, j


def _pad_sizes(seg: str):
    """(start, end) offsets in seg of each pad's (size ..) clause, for pads only (not fp_text etc.)."""
    out = []
    for m in re.finditer(r"\(pad \"", seg):
        i, d, q = m.start(), 0, False
        j = i
        while True:
            ch = seg[j]
            if ch == '"':
                q = not q
            elif not q:
                d += {"(": 1, ")": -1}.get(ch, 0)
            j += 1
            if d == 0 and not q:
                break
        s = _SZ.search(seg, i, j)
        out.append((i, j, s))
    return out


def narrow(text: str) -> str:
    a, b = _span(text)
    seg = text[a:b]
    pads = _pad_sizes(seg)
    assert len(pads) >= 64
    n = 0
    for _, _, s in reversed(pads):
        x, y = s.group(1), s.group(2)
        if OLD not in (x, y):
            continue
        assert not (x == OLD and y == OLD), "square pad"
        nx = NEW if x == OLD else x
        ny = NEW if y == OLD else y
        seg = seg[:s.start()] + f"(size {nx} {ny})" + seg[s.end():]
        n += 1
    assert n == 64, n
    return text[:a] + seg + text[b:]


def restore(text: str) -> str:
    a, b = _span(text)
    seg = text[a:b]
    n = 0
    for _, _, s in reversed(_pad_sizes(seg)):
        x, y = s.group(1), s.group(2)
        if NEW in (x, y):
            seg = seg[:s.start()] + f"(size {OLD if x == NEW else x} {OLD if y == NEW and x != NEW else y})" + seg[s.end():]
            n += 1
    assert n == 64, n
    return text[:a] + seg + text[b:]


def prepare():
    src = sw.RUN1 / "placed.kicad_pcb"
    assert hashlib.sha256(src.read_bytes()).hexdigest().startswith(sw.SHA_PREFIX)
    IN.mkdir(parents=True, exist_ok=True)
    s = src.read_text()
    t = narrow(s)
    (IN / "placed.kicad_pcb").write_text(t)
    shutil.copyfile(sw.RUN1 / "placed.kicad_pro", IN / "placed.kicad_pro")
    d = [x for x in difflib.unified_diff(s.splitlines(), t.splitlines(), lineterm="", n=0)
         if not x.startswith(("---", "+++", "@@"))]
    assert len(d) == 128 and restore(t) == s
    print(json.dumps({"in": str(IN), "changed_lines": len(d) // 2, "roundtrip": True}))


def control():
    src = sw.RUN1 / "placed.kicad_pcb"
    s = src.read_text()
    res = {"roundtrip": restore(narrow(s)) == s}
    pro_eq = (IN / "placed.kicad_pro").read_bytes() == (sw.RUN1 / "placed.kicad_pro").read_bytes()
    res["pro_byte_equal"] = pro_eq
    w = OUT / "ctrl"
    w.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(IN / "placed.kicad_pcb", w / "board.kicad_pcb")
    shutil.copyfile(IN / "placed.kicad_pro", w / "board.kicad_pro")
    t = sw.build_input(w / "board.kicad_pcb", w / "board.dsn")
    stored = (sw.RUN1 / "fr-work" / "board.dsn").read_text()
    a, b = sw.norm(stored).splitlines(), sw.norm(t).splitlines()
    diff = [x for x in difflib.unified_diff(a, b, lineterm="", n=0)
            if not x.startswith(("---", "+++", "@@")) and x[1:].strip()]
    res["dsn_diff_lines"] = len(diff)
    res["dsn_diff_sample"] = [x[:160] for x in diff[:3]]
    pads = re.findall(r"\(padstack\s+(\S+)", t)
    # padstacks used by the lqfp image: find image block
    m = re.search(r'\(image\s+"?[^\s"]*lqfp64_pad_mod_hand[^\n]*\n(.*?)\n\s*\(image|\)\s*\n\s*\(padstack', t, re.S)
    pins = re.findall(r"\(pin\s+(\S+)", m.group(1)) if m else []
    sizes = {}
    for ps in set(pins):
        pm = re.search(r"\(padstack\s+" + re.escape(ps) + r"\b.*?\n\s*\)\s*\n", t, re.S)
        if pm:
            sizes[ps] = sorted(set(re.findall(r"\(rect\s+\S+\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)\)", pm.group(0))))
    res["lqfp_pin_padstacks"] = {k: v[:3] for k, v in sizes.items()}
    res["n_pins_found"] = len(pins)

    def small(r):
        x0, y0, x1, y1 = map(float, r)
        return round(min(abs(x1 - x0), abs(y1 - y0)))  # DSN unit is um
    res["smaller_sides_um"] = sorted({small(r) for v in sizes.values() for r in v})
    pin_lines = sum(1 for x in diff if "(pin " in x)
    res["dsn_diff_pin_lines"] = pin_lines
    res["dsn_diff_other_sample"] = [x[:120] for x in diff if "(pin " not in x][:6]
    res["PASS"] = bool(res["roundtrip"] and pro_eq and res["smaller_sides_um"] == [290] and res["n_pins_found"] == 64
                       and pin_lines == 128)
    (OUT / "control.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ("PASS", "roundtrip", "pro_byte_equal", "dsn_diff_lines", "smaller_sides_um", "n_pins_found")}))


def gate():
    for d in Path("runs/jobs").iterdir():
        if d.is_dir() and (d / "pid").exists() and not (d / "exit_code").exists():
            return f"{d.name} has a pid file and no exit_code"
    if float(Path("/proc/loadavg").read_text().split()[0]) >= 8:
        return "load >= 8"
    return None


def seg_lengths(board: Path, widths=(0.2898, 0.5)) -> dict:
    """total length (mm) of segments of each width on the whole board (informational)."""
    txt = board.read_text()
    tot = {str(w): 0.0 for w in widths}
    pat = r"\(segment\s+\(start ([-\d.]+) ([-\d.]+)\)\s+\(end ([-\d.]+) ([-\d.]+)\)\s+\(width ([\d.]+)\)"
    for m in re.finditer(pat, txt):
        x0, y0, x1, y1, w = map(float, m.groups())
        for k in widths:
            if abs(w - k) < 1e-6:
                tot[str(k)] += ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    return {k: round(v, 3) for k, v in tot.items()}


def ses_sha(d: Path) -> dict:
    return {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted((d / "fr-work").glob("*.ses"))}


def route(tag: str | None = None, seed: int = 0):
    ctl = json.loads((OUT / "control.json").read_text())
    if not ctl["PASS"]:
        print(json.dumps({"word": "NOT MEASURED", "why": "control failed"}))
        return
    g = gate()
    if tag and not g and float(Path("/proc/loadavg").read_text().split()[0]) >= 1.0:
        g = "1-minute load >= 1.0"
    if g:
        print(json.dumps({"word": "NOT RUN", "gate": g}))
        return
    IND, OUTD = (IN, OUTB) if not tag else (OUT / f"in-{tag}", OUT / f"out-{tag}")
    if tag:
        IND.mkdir(exist_ok=True)
        for n in ("placed.kicad_pcb", "placed.kicad_pro"):
            shutil.copyfile(IN / n, IND / n)
    placed, routed = IND / "placed.kicad_pcb", IND / "routed.kicad_pcb"
    log = open(IND / "router.log", "w")
    up0 = Path("/proc/loadavg").read_text().strip()
    t0 = time.monotonic()
    p = subprocess.Popen(["uv", "run", "python", "-m", "router.fr_keepout", str(placed), str(routed), "300", str(seed)],
                         stdout=log, stderr=subprocess.STDOUT)
    try:
        p.wait(timeout=340)
    except subprocess.TimeoutExpired:
        p.kill()
    res = {"tag": tag or "1", "seed": seed, "wall_s": round(time.monotonic() - t0, 1), "rc": p.returncode, "loadavg_before": up0,
           "loadavg_after": Path("/proc/loadavg").read_text().strip()}
    RES = OUT / ("result.json" if not tag else f"result-{tag}.json")
    if not routed.exists() or p.returncode != 0:
        res["word"] = "NOT MEASURED"
        res["why"] = "route did not finish"
        RES.write_text(json.dumps(res, indent=1))
        print(json.dumps(res))
        return
    OUTD.mkdir(exist_ok=True)
    rest = restore(routed.read_text())
    out = OUTD / "routed.kicad_pcb"
    out.write_text(rest)
    shutil.copyfile(sw.RUN1 / "placed.kicad_pro", OUTD / "routed.kicad_pro")
    real = sw.RUN1 / "placed.kicad_pcb"
    from eval import drc, metrics
    t = metrics.tiers(str(real), str(out))
    res.update(T0=t["T0_integrity_ok"], T1=t["T1_shorts"], T2=t["T2_legal_completion"], T3=t["T3_drc_errors"],
               open=t["detail"].get("unconnected_legal"))
    dest = OUTD / "routed_drc.json"
    drc.run(out, rules_from=real, severity_overrides=metrics.POLICY, keep_json=dest)
    d = json.loads(dest.read_text())
    run1 = json.loads((sw.RUN1 / "routed_drc.json").read_text())
    c = sw.count(d, run1)
    res["count"] = c
    # wires by width in every ses
    wires = {}
    for f in sorted((IND / "fr-work").glob("*.ses")):
        txt = f.read_text()
        r = re.search(r"\(resolution\s+(\w+)\s+(\d+)\)", txt)
        div = float(r.group(2)) if r else 1.0
        scale = 1.0 if (r and r.group(1) == "um") else 1000.0
        cnt = {}
        for m in re.finditer(r"\(path\s+\S+\s+([\d.]+)", txt):
            um = round(float(m.group(1)) / div * scale)
            cnt[um] = cnt.get(um, 0) + 1
        wires[f.name] = cnt
    res["ses_wires_by_width"] = wires
    res["ses_sha256"] = ses_sha(IND)
    res["len_mm"] = seg_lengths(out)
    res["nets_nothing_open"] = sum(1 for n in {e["net"] for e in sw.listed()} if sw.open_by_net(d).get(n, 0) == 0)
    res["resolution_note"] = "units per resolution line, see ses"
    res["neck_wires"] = sum(n for cnt in wires.values() for w, n in cnt.items() if w < 500)
    res["widths"] = sw.widths(out, {e["net"] for e in sw.listed()})
    # violations by type and those naming a pad of the lqfp part
    ref = [it.get("description", "") for v in d.get("violations", []) for it in v.get("items", [])]
    by = {}
    named = 0
    base = sw.BASE_TYPES
    for v in d.get("violations", []):
        if v["type"] in base:
            continue
        by[v["type"]] = by.get(v["type"], 0) + 1
        if any("U1" in it.get("description", "") or "lqfp" in it.get("description", "").lower() for it in v.get("items", [])):
            named += 1
    res["new_type_counts"] = by
    res["new_type_naming_the_part"] = named
    base_t = json.loads((sw.OUT / "baseline.json").read_text())
    if res["T0"] is not True:
        word = "NOT MEASURED"
    elif res["neck_wires"] == 0:
        word = "NECK-NOT-FIRED"
    elif res["T1"] > 0 or res["T3"] > 0 or set(c["types"]) - base:
        word = "NECK-ROUTE-ERRORS"
    else:
        k = c["closed_strict"]
        word = "NECK-ROUTE-FEASIBLE" if k >= 28 else "NECK-ROUTE-PARTIAL" if k >= 10 else "NECK-ROUTE-NO"
    res["word"] = word
    res["baseline_open"] = base_t["open"]
    RES.write_text(json.dumps(res, indent=1))
    print(json.dumps({"word": word, "closed_strict": c["closed_strict"], "open": res["open"], "T0": res["T0"],
                      "T1": res["T1"], "T2": res["T2"], "T3": res["T3"], "neck_wires": res["neck_wires"],
                      "new_types": by, "wall_s": res["wall_s"]}))


def _args(argv):
    tag, seed, i = None, 0, 0
    while i < len(argv):
        if argv[i] == "--tag":
            tag, i = argv[i + 1], i + 2
        elif argv[i] == "--seed":
            seed, i = int(argv[i + 1]), i + 2
        else:
            raise SystemExit(f"unknown argument {argv[i]}")
    return tag, seed


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "route":
        t, sd = _args(sys.argv[2:])
        route(t, sd)
    else:
        {"prepare": prepare, "control": control}.get(cmd, lambda: print(__doc__))()
