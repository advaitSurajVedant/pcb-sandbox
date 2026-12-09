"""E579 read: runs/e579/dev/dev_rows.jsonl -> autopsy causes per routed board -> runs/e579/dev.md with the words.
usage: uv run python scripts/e579_dev_table.py   (offline; run at the read step)"""
import importlib.util
import json
import statistics
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs/e579"
STORED_PS = 8          # v74 PSLab stored opens (dev-v2-rs2 summary)
BAND = {"bobc": (20, 38), "ch_own": (28, 44)}


def causes(r):
    p = subprocess.run([sys.executable, str(ROOT / "tools/autopsy.py"), "board", r["routed"], "--input", r["input"]],
                       cwd=ROOT, capture_output=True, text=True)
    try:
        a, _ = json.JSONDecoder().raw_decode(p.stdout.lstrip())
        c = a.get("classes") or {}
    except Exception as e:
        c = {}
        print("FAIL autopsy parse", r.get("routed"), type(e).__name__, file=sys.stderr)
    if not c:
        print("FAIL empty causes", r.get("routed"), p.stderr[-600:], file=sys.stderr)
    return c


def needless(r):
    """Needless vias = autopsy via_plan (vias on nets one layer could carry, D012); not e605_inner2.py (plane read blind)."""
    try:
        sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
        au = importlib.util.module_from_spec(sp)
        sys.modules["autopsy"] = au
        sp.loader.exec_module(au)
        return au.via_plan_only(r["routed"], r["input"]).get("needless_vias")
    except Exception as e:
        print("FAIL needless", r.get("routed"), type(e).__name__, e, file=sys.stderr)
        return None


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT / "dev/dev_rows.jsonl"
    rows = [json.loads(x) for x in src.read_text().splitlines()]
    for r in rows:
        r["causes"] = causes(r) if r.get("opens") is not None else {}
        r["needless"] = needless(r) if r.get("opens") is not None else None
    L = ["| board | run | arm | opens | free | via | wires | walled | vias | seconds | shorts | drc | needless vias (autopsy via_plan) |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda x: (x["board"], x["run"], x["arm"])):
        c = r["causes"]
        L.append(f"| {r['board'].replace('pcbench__', '')[:28]} | {r['run']} | {r['arm']} | {r['opens']} | {c.get('free')} | {c.get('via')} | "
                 f"{c.get('wires')} | {c.get('walled')} | {r['vias']} | {r['seconds']} | {r['shorts']} | {r['drc_errors']} | {r['needless']} |")
    g = lambda b, a: sorted((x for x in rows if x["board"] == b and x["arm"] == a), key=lambda x: x["run"])
    ps = "pcbench__kitspace_PSLab"
    p74, p75 = g(ps, "v74"), g(ps, "v75")
    void = bool(p74) and any(abs(x["opens"] - STORED_PS) > 3 for x in p74 if x["opens"] is not None)
    gain = len(p74) == 3 and len(p75) == 3 and all(b["opens"] < a["opens"] for a, b in zip(p74, p75))
    loss = any(g(b, "v75") and g(b, "v74") and g(b, "v75")[0]["opens"] > g(b, "v74")[0]["opens"]
               for b in ("pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator", "pcbench__karabas-nano_karabas-nano-revB"))
    more = any(g(b, "v75") and g(b, "v74") and g(b, "v75")[0]["opens"] > g(b, "v74")[0]["opens"]
               for b in {x["board"] for x in rows if x["kind"] == "dev"})
    word = "VOID" if void else "DEV-LOSS" if loss else "DEV-GAIN" if gain and not more else "FLAT"
    L += ["", f"DEV WORD: {word} (PSLab v74 opens {[x['opens'] for x in p74]}, v75 {[x['opens'] for x in p75]})"]
    ev = []
    for b in ("bobc", "ch_own"):
        a, c = g(b, "v74"), g(b, "v75")
        lo, hi = BAND[b]
        v = any(x["opens"] is None or not lo <= x["opens"] <= hi for x in a)
        viaopen = lambda xs: [x["causes"].get("via") for x in xs]
        L.append(f"{b}: v74 opens {[x['opens'] for x in a]} via-cause {viaopen(a)}; v75 opens {[x['opens'] for x in c]} via-cause {viaopen(c)}"
                 + (" VOID (v74 outside band)" if v else ""))
        if not v and len(a) == 2 and len(c) == 2 and None not in viaopen(a + c):
            ok = max(viaopen(c)) < min(viaopen(a)) and statistics.median(x["opens"] for x in c) <= statistics.median(x["opens"] for x in a) + 2
            ev.append(ok)
    L.append("EXTRA WORD: " + ("E2E-VIA" if ev and all(ev) else "E2E-NONE" if ev else "VOID"))
    (OUT / "dev.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[-4:]))


if __name__ == "__main__":
    main()
