"""E604 table: reads runs/e604/rows.jsonl, writes runs/e604/table.md with the word and the PLANES line. Own numbers."""
import importlib.util
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
au = importlib.util.module_from_spec(spec)
sys.modules["autopsy"] = au
spec.loader.exec_module(au)
SUITE = ROOT / "runs/suites/dev-v2-rs2"
DIRS = {"P8000": "pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator", "srambo": "pcbench__srambo_1_srambo_1",
        "tiny8088": "pcbench__tiny-8088_Computer", "Control": "pcbench__kitspace_Control_20Board",
        "ExG": "pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield"}
PLANE_NETS = {"AGND", "GND", "3.3V_ISO", "AVDD", "VIN_ISO", "VCC"}
SEG = re.compile(r'\(segment\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\).*?\(layer "([^"]+)"\).*?\(net ("?[^)]+"?)\)', re.S)


def inner_mm(path):
    t = Path(path).read_text()
    names = {m.group(1): m.group(2) for m in re.finditer(r'\(net (\d+) "([^"]*)"\)', t)}
    tot = 0.0
    for m in SEG.finditer(t):
        if not m.group(5).startswith("In"):
            continue
        n = m.group(6).strip('"')
        n = names.get(n, n)
        if n in PLANE_NETS:
            continue
        tot += math.hypot(float(m.group(3)) - float(m.group(1)), float(m.group(4)) - float(m.group(2)))
    return round(tot, 1)


STORED = ROOT / "runs/eval/fr-keepout@v74-e14-t1/dev-v2-rs2"
_bt = {}


def by_type(board, inp):
    key = str(board)
    if key not in _bt:
        sys.path.insert(0, str(ROOT))
        from eval import drc, metrics
        s = drc.run(board, rules_from=inp, severity_overrides=metrics.POLICY)
        _bt[key] = {t: c.get("error", 0) for t, c in s["by_type"].items() if c.get("error", 0)}
    return _bt[key]


def new_drc(r):
    """DRC error types/counts beyond the stored v74 t1 board's (inherited input errors do not count)."""
    d = STORED / DIRS[r["board"]] / "s0"
    try:
        ours = by_type(r["routed"], d / "input.kicad_pcb")
        st = by_type(d / "routed.kicad_pcb", d / "input.kicad_pcb")
    except Exception:
        return None
    return {t: n for t, n in ours.items() if n > st.get(t, 0)}


def clean(r):
    """0 opens, 0 shorts, no DRC type/count beyond the stored board's."""
    return bool(r) and r["opens"] == 0 and not r["shorts"] and r.get("new_drc") == {}


def main():
    rows = [json.loads(x) for x in (ROOT / "runs/e604/rows.jsonl").read_text().splitlines()]
    L = ["| row | board | cost | planes | opens | shorts | DRC | new DRC | vias | needless | inner sig mm | s |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    R = {}
    for r in rows:
        nv = im = None
        if r.get("rc") == 0 and Path(r["routed"]).is_file():
            inp = SUITE / DIRS[r["board"]] / "input.kicad_pcb"
            try:
                nv = au.via_plan_only(r["routed"], str(inp)).get("needless_vias")
            except Exception as e:
                nv = "err " + type(e).__name__
            if r["board"] == "ExG":
                im = inner_mm(r["routed"])
        r["needless"], r["inner"] = nv, im
        r["new_drc"] = new_drc(r) if r.get("rc") == 0 and Path(r["routed"]).is_file() else None
        R[(r["board"], r["cost"], r["planes"])] = r
        L.append(f"| {r['row']} | {r['board']} | {r['cost']} | {r['planes']} | {r['opens']} | {r['shorts']} | "
                 f"{r['drc_errors']} | {r['new_drc']} | {r['vias']} | {nv} | {im} | {r['seconds']} |")
    vote = ["srambo", "tiny8088", "P8000"]
    c50 = {b: R.get((b, 50, False)) for b in vote}
    if sum(1 for b in vote if not clean(c50[b])) >= 2:
        word = "VOID"
    else:
        sq = 0
        any_clean = False
        for b in vote:
            base = c50[b]
            for c in (100, 200):
                d = R.get((b, c, False))
                if clean(d):
                    any_clean = True
                    if (isinstance(d["needless"], int) and base and isinstance(base["needless"], int)
                            and base["needless"] > 0 and d["needless"] <= 0.7 * base["needless"]):
                        sq += 1
                        break
        word = "SQUEEZE" if sq >= 2 else ("FLAT" if any_clean else "COSTS-OPENS")
    a, b = R.get(("ExG", 50, False)), R.get(("ExG", 50, True))
    if not (a and b) or a["inner"] is None or b["inner"] is None:
        pl = "PLANES-NA (row 15 or 16 missing)"
    else:
        if b["inner"] >= 0.5 * a["inner"]:
            pl = "PLANES-VOID"
        elif b["opens"] >= a["opens"] + 3:
            pl = "PLANES-COSTS"
        elif b["inner"] <= 0.2 * a["inner"] and b["opens"] <= a["opens"]:
            pl = "PLANES-HOLD"
        else:
            pl = "PLANES-MIXED"
        pl += f" (row16 inner {b['inner']} mm, opens {b['opens']}; row15 inner {a['inner']} mm, opens {a['opens']})"
    L += ["", f"rows: {len(rows)}", f"WORD: {word}", f"PLANES: {pl}", "Own numbers, informational."]
    (ROOT / "runs/e604/table.md").write_text("\n".join(L) + "\n")
    print(word, pl[:80])


if __name__ == "__main__":
    main()
