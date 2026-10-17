"""fr-regions PART 1 (informational): per large not-clean board and run, Freerouting's pass list and class.
Writes runs/builder/fr-regions-v1/part1.json; prints a short summary."""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
PASS = re.compile(r"Auto-routing pass #(\d+).*?completed in ([\d.]+) seconds.*?\((\d+) unrouted and (\d+) violations\)")


def band_map():
    sys.path.insert(0, str(ROOT / "scoreboard/tools"))
    try:
        import e9_tables as et
    except Exception:
        import importlib
        et = importlib.import_module("scoreboard.tools.e9_tables")
    return {b["id"]: b for b in et.manifest("dev-v2-rs")["boards"]}


def main():
    bm = band_map()
    out = {}
    for run in (1, 2, 3):
        base = ROOT / f"runs/eval/fr-keepout@v34-e9-r{run}/dev-v2-rs"
        for line in (base / "results.jsonl").read_text().splitlines():
            r = json.loads(line)
            b = r["board"]
            if bm.get(b, {}).get("band") != "large":
                continue
            t = r.get("tiers", {})
            if t.get("clean_pass"):
                continue
            d = base / b / "s0"
            fl = d / "fr-work/freerouting.log"
            txt = fl.read_text(errors="replace") if fl.exists() else ""
            passes = [(float(m[1]), int(m[2]), int(m[3])) for m in PASS.findall(txt)]
            stop = "timeout" if "timeout" in txt.lower() else ("done" if passes else "none")
            u = [p[1] for p in passes]
            drop = (u[-3] - u[-1]) / u[-3] if len(u) >= 3 and u[-3] else None
            det = (t.get("detail") or {})
            out.setdefault(b, {"pads": bm[b].get("pads")})[f"r{run}"] = {
                "passes": passes, "stop": stop, "unrouted_end_fr": u[-1] if u else None,
                "runtime_s": r.get("runtime_s"), "status": r.get("status"),
                "last2_drop": None if drop is None else round(drop, 3),
                "class": None if drop is None else ("time-bound" if drop >= 0.05 else "space-bound"),
                "detail_keys": list(det)[:8] if run == 1 else None,
            }
    p = ROOT / "runs/builder/fr-regions-v1"
    p.mkdir(parents=True, exist_ok=True)
    (p / "part1.json").write_text(json.dumps(out, indent=1))
    for b, v in out.items():
        r1 = v.get("r1", {})
        print(b[:40], v["pads"], r1.get("class"), r1.get("stop"), r1.get("unrouted_end_fr"), r1.get("last2_drop"), r1.get("runtime_s"))


main()
