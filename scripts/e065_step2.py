"""E065 step 2 (--wide) (informational): core-only pass (core budget 120 s) on the large dev-v2 boards, DRC on core copper.
usage: e065_step2.py <board_id> [...]  -> runs/builder/e065/<id>/stats.json ; then `e065_step2.py --merge`."""
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from bundle_core_step1 import drc  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs/builder/e065/s2"
BASE = ROOT / "scoreboard/reports/e11-m2-baseline-dev-v2-v40.json"


def run(bid):
    src = ROOT / "runs/suites/dev-v2" / bid / "input.kicad_pcb"
    wd = OUT / bid
    wd.mkdir(parents=True, exist_ok=True)
    dst = wd / "core.kicad_pcb"
    t = time.monotonic()
    r = subprocess.run([sys.executable, "-m", "router.bundle_core", str(src), str(dst), "480", "0", "--core-only", "--wide"],
                       capture_output=True, text=True, cwd=ROOT, timeout=500)
    secs = round(time.monotonic() - t)
    try:
        st = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        st = {"fail": (r.stderr or "")[-200:]}
    if dst.exists():
        base = drc(src, wd / "drc_in.json")
        out = drc(dst, wd / "drc_core.json")
        key = lambda v: (v["type"], json.dumps(v["items"][0].get("pos"), sort_keys=True) if v.get("items") else "")
        bk = {key(v) for v in (base or [])}
        new = [v for v in (out or []) if key(v) not in bk]
        st["new_drc"] = len(new) if out is not None else None
        by = {}
        for v in new:
            by[v["type"]] = by.get(v["type"], 0) + 1
        st["new_drc_types"] = by
    st.pop("vias", None)
    st["board"], st["wall_s"] = bid, secs
    (wd / "stats.json").write_text(json.dumps(st))
    return bid


def merge():
    rows = {r["board"]: r for r in json.loads(BASE.read_text())["rows"]}
    out = []
    for bid, b in rows.items():
        p = OUT / bid / "stats.json"
        s = json.loads(p.read_text()) if p.exists() else {"fail": "not run"}
        conns = s.get("conns") or 0
        made = s.get("core_total") or 0
        lawful = s.get("new_drc") == 0
        out.append({"board": bid, "conns": conns, "found": s.get("ribbon_conns"), "made": made,
                    "share": round(made / conns, 3) if conns else 0, "new_drc": s.get("new_drc"),
                    "drc_types": s.get("new_drc_types"), "core_s": s.get("runtime_s"), "wall_s": s.get("wall_s"),
                    "left_reasons": s.get("left_reasons"), "corridors_placed": s.get("corridors_placed"),
                    "corridors_left": s.get("corridors_left"), "v40_open_median": b["v40_opens"][1] if False else sorted(b["v40_opens"])[1],
                    "fail": s.get("fail"), "pass": bool(conns and made / conns >= 0.2 and lawful and (s.get("runtime_s") or 999) <= 120)})
    n = sum(r["pass"] for r in out)
    summ = {"boards": len(out), "pass_boards": n, "gate_met": n >= 8,
            "total_conns": sum(r["conns"] for r in out), "total_made": sum(r["made"] for r in out)}
    (OUT.parent / "step2.json").write_text(json.dumps({"rows": out, "summary": summ}, indent=1))
    for r in out:
        print(r["board"][9:40], r["conns"], r["found"], r["made"], r["share"], r["new_drc"], r["core_s"], r["pass"], r["left_reasons"])
    print(summ)


if __name__ == "__main__":
    if sys.argv[1] == "--merge":
        merge()
    else:
        with ThreadPoolExecutor(4) as ex:
            list(ex.map(run, sys.argv[1:]))
