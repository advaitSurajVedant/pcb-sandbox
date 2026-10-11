"""pcb-r6xi CHECK 0 and PART B (stored files only; no routing). Tables go to runs/builder/route-repeat/.
usage: route_repeat.py"""
import glob
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
E = ROOT / "runs/eval"
OUT = ROOT / "runs/builder/route-repeat"
SKIP = {"s", "remaining_s", "drc0_s", "end_left_s", "reserve_s", "total_s"}
STAGES = ["legalize", "starved", "reroute", "stub", "stitch", "fallback"]
FRLOG_RE = re.compile(r"Auto-routing stage completed( with timeout)?:.*?completed in ([\d.]+) seconds.*?\((\d+) unrouted")


def sha(p):
    p = Path(p)
    return hashlib.sha256(p.read_bytes()).hexdigest()[:8] if p.exists() else None


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if k not in SKIP}
    if isinstance(o, list):
        return [strip(v) for v in o]
    return o


def load_log(p):
    p = Path(p)
    if not p.exists():
        return None
    for ln in reversed(p.read_text().splitlines()):
        if ln.startswith("{"):
            try:
                return json.loads(ln)
            except Exception:
                return None
    return None


def final_open(j):
    for st in ("fallback", "stitch", "stub", "reroute"):
        a = (j.get(st) or {}).get("after")
        if isinstance(a, list) and len(a) > 1:
            return a[1]
    return (j.get("fr_final") or {}).get("unrouted")


def fr_end(d):
    """(how Freerouting's stage ended, stage seconds) from fr-work/freerouting.log"""
    p = Path(d) / "freerouting.log"
    if not p.exists():
        return "missing", None
    t = p.read_text()
    m = None
    for m in FRLOG_RE.finditer(t):
        pass
    if m is None:
        return "no-stage-line", None
    secs = float(m.group(2))
    if m.group(1):
        return "timeout", secs
    if "Stopping the auto-router" in t:
        return "own-stop" if int(m.group(3)) > 0 else "own-stop-0", secs
    return "complete" if int(m.group(3)) == 0 else "ended-unrouted", secs


def row(logp, frdir, placed=None):
    j = load_log(logp)
    if j is None:
        return {"state": "missing"}
    end, secs = fr_end(frdir)
    rr = j.get("reroute") or {}
    fb = j.get("fallback") or {}
    return {"state": "ok", "placed": sha(placed) if placed else None, "ses": sha(Path(frdir) / "board.ses"),
            "fr_unrouted": (j.get("fr_final") or {}).get("unrouted"), "fr_end": end, "fr_s": secs,
            "job_timeout_s": j.get("job_timeout_s"), "rr_rounds": len(rr.get("rounds") or []),
            "rr_improved": (rr.get("after") != rr.get("before")) if rr.get("before") else None,
            "fb_tried": fb.get("tried"), "fb_fail": fb.get("routed_fail"), "fb_acc": fb.get("added"),
            "final_open": final_open(j), "total_s": j.get("total_s"), "stages": {k: strip(j.get(k)) for k in STAGES},
            "left_s": round(float(j.get("budget_s", 300)) - float(j.get("total_s", 0)), 1) if j.get("total_s") else None}


# ---- CHECK 0
JS = "joint-search-v2-place-v1-p1"
c0 = []
for r in ("placement-v4-place-v1-p1", "placement-v4-place-v1-p1-aa2", "placement-v4-place-v1-p1-aa3"):
    c0.append((r, E / r / "place-v1/RX5808_diversityModule"))
c0.append((JS + " scorer", E / JS / "place-v1/RX5808_diversityModule"))
for k in sorted(glob.glob(str(E / JS / "place-v1/RX5808_diversityModule/place/placed.ps-work/*/router.log"))):
    c0.append((JS + " search " + Path(k).parent.name, Path(k).parent))
for r in (JS, JS + "-rr"):
    c0.append((r + " scorer", E / r / "place-v1/74Logic_SA_ADC_SA-ADC"))
    for k in sorted(glob.glob(str(E / r / "place-v1/74Logic_SA_ADC_SA-ADC/place/placed.ps-work/*/router.log"))):
        c0.append((r + " search " + Path(k).parent.name, Path(k).parent))
lines, tsv = [], ["route\tplaced\tses\tfr_unrouted\tfr_end\tfr_s\trr_rounds\trr_improved\tfb_tried\tfb_fail\tfb_acc\tfinal_open\ttotal_s"]
for name, d in c0:
    x = row(d / "router.log", d / "fr-work", d / "placed.kicad_pcb")
    if x["state"] != "ok":
        tsv.append(name + "\tmissing")
        continue
    tsv.append(name + "\t" + "\t".join(str(x[k]) for k in ("placed", "ses", "fr_unrouted", "fr_end", "fr_s", "rr_rounds", "rr_improved", "fb_tried", "fb_fail", "fb_acc", "final_open", "total_s")))
(OUT / "check0.tsv").write_text("\n".join(tsv) + "\n")


# ---- PART B
def part_b(suite, runs, boards, fn):
    res = []
    for b in boards:
        rs = [fn(r, b) for r in runs]
        res.append((b, rs))
    tsv = ["board\tses_equal\tplaced_equal\tfinal_open\tfr_end\tfr_s\tleft_s\tfirst_diff_stage\ttimeout_any\tnear_cap_any\town_stop_unrouted_3of3"]
    cnt = {"boards": len(res), "missing": 0, "b1": 0, "b1_stage": {}, "b2": 0, "b2_with_timeout": 0, "b2_none": 0, "b3": 0, "b3_min_left_s": None,
           "b4": 0, "placed_unequal": 0}
    for b, rs in res:
        if any(r["state"] != "ok" for r in rs):
            tsv.append(b + "\tmissing")
            cnt["missing"] += 1
            continue
        ses_eq = len({r["ses"] for r in rs}) == 1
        pl_eq = len({r["placed"] for r in rs}) == 1 if rs[0]["placed"] else None
        if pl_eq is False:
            cnt["placed_unequal"] += 1
        fo = [r["final_open"] for r in rs]
        first = ""
        if ses_eq and len(set(fo)) > 1:
            cnt["b1"] += 1
            first = next((s for s in STAGES if len({json.dumps(r["stages"][s], sort_keys=True) for r in rs}) > 1), "none-in-records")
            cnt["b1_stage"][first] = cnt["b1_stage"].get(first, 0) + 1
            oc = next((s for s in STAGES if len({json.dumps({k: (r["stages"][s] or {}).get(k) for k in ("after", "added", "deleted")}, sort_keys=True) for r in rs}) > 1), "none")
            cnt.setdefault("b1_first_outcome_stage", {})
            cnt["b1_first_outcome_stage"][oc] = cnt["b1_first_outcome_stage"].get(oc, 0) + 1
            first = first + "/outcome:" + oc
        to = any(r["fr_end"] == "timeout" for r in rs)
        if not ses_eq:
            cnt["b2"] += 1
            cnt["b2_with_timeout" if to else "b2_none"] += 1
        own = all(r["fr_end"] == "own-stop" for r in rs)
        left = None
        if own:
            cnt["b3"] += 1
            left = min(r["left_s"] for r in rs if r["left_s"] is not None)
            cnt["b3_min_left_s"] = left if cnt["b3_min_left_s"] is None else min(cnt["b3_min_left_s"], left)
        near = any(r["fr_end"] == "timeout" or (r["fr_s"] is not None and r["job_timeout_s"] and r["fr_s"] >= r["job_timeout_s"] - 15) for r in rs)
        cnt["b4"] += near
        tsv.append("\t".join([b, str(ses_eq), str(pl_eq), "/".join(map(str, fo)), "/".join(r["fr_end"] for r in rs),
                              "/".join(str(r["fr_s"]) for r in rs), "/".join(str(r["left_s"]) for r in rs), first, str(to), str(near), str(own)]))
    (OUT / f"partb-{suite}.tsv").write_text("\n".join(tsv) + "\n")
    return cnt


dev = sorted(p.name for p in (E / "fr-keepout@v21-e6-aa1/dev-v2").iterdir() if p.is_dir())


def dv(r, b):
    d = E / r / "dev-v2" / b / "s0"
    x = row(d / "candidate.log", d / "fr-work", d / "input.kicad_pcb")
    return x


pl = sorted(p.name for p in (E / "placement-v4-place-v1-p1/place-v1").iterdir() if p.is_dir() and not p.name.startswith("."))


def pv(r, b):
    d = E / r / "place-v1" / b
    return row(d / "router.log", d / "fr-work", d / "placed.kicad_pcb")


out = {"dev-v2": part_b("dev-v2", [f"fr-keepout@v21-e6-aa{i}" for i in (1, 2, 3)], dev, dv),
       "place-v1": part_b("place-v1", ["placement-v4-place-v1-p1", "placement-v4-place-v1-p1-aa2", "placement-v4-place-v1-p1-aa3"], pl, pv)}
(OUT / "partb-counts.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out))
print(len(c0), "check0 rows")
