"""pcb-3yu step 2 D: build runs/builder/v21-step2/table.jsonl and print a short summary (informational)."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "runs/builder/v21-step2"
REF = ROOT / "scoreboard/reports/2026-10-10-fr-keepout-v20-e5.json"


def last_json(p: Path) -> dict:
    try:
        ls = [ln for ln in p.read_text().splitlines() if ln.startswith("{")]
        return json.loads(ls[-1]) if ls else {}
    except Exception:  # noqa: BLE001
        return {}


def find_fb(o):
    if isinstance(o, dict):
        if "fallback" in o and isinstance(o["fallback"], dict):
            return o["fallback"]
        for v in o.values():
            r = find_fb(v)
            if r:
                return r
    return None


def sc(d: Path, v: str) -> dict:
    p = d / f"score-{v}.json"
    if not p.exists():
        return {}
    s = json.loads(p.read_text())
    lp = s.get("loop", {})
    r = lp.get("rounds")
    return {"rounds": r, "converged30": bool(lp.get("converged")) and r is not None and r <= 30,
            "deleted": lp.get("deleted"), "deleted_own": lp.get("deleted_fallback"),
            "deleted_fr": (lp.get("deleted") - lp.get("deleted_fallback")) if lp.get("deleted") is not None else None,
            "T0": s.get("T0_integrity_ok"), "shorts": s.get("T1_shorts"), "T2": s.get("T2_legal_completion"),
            "err": s.get("error"), "tiers_rounds": s.get("prune_rounds")}


rows = []
for d in sorted(OUT.glob("pcbench__*")):
    run = json.loads((d / "run.json").read_text()) if (d / "run.json").exists() else {}
    log = last_json(d / "candidate.log")
    fb = find_fb(log) or {}
    cl = fb.get("cleanup", {})
    row = {"board": d.name, "wall_s": run.get("wall_s"), "status": run.get("status"),
           "stopped": fb.get("stopped"), "added": fb.get("added"), "reserve_s": fb.get("reserve_s"),
           "end_left_s": fb.get("end_left_s"),
           "cleanup": {k: cl.get(k) for k in ("rounds", "own", "groups", "deleted", "by_deadline", "capped",
                                              "checked", "emptied", "s")} if cl else None,
           "pre_fallback": sc(d, "pre_fallback"), "pre_cleanup": sc(d, "pre_cleanup") or None, "routed": sc(d, "routed")}
    rows.append(row)
(OUT / "table.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
print(len(rows), "rows")
for r in rows:
    pf, pc, rt = r["pre_fallback"], r["pre_cleanup"] or {}, r["routed"]
    c = r["cleanup"] or {}
    print(r["board"][9:34].ljust(25), r["wall_s"], r["status"], "add", r["added"], "left", r["end_left_s"],
          "res", r["reserve_s"], "stop", r["stopped"], "|cl", c.get("rounds"), c.get("deleted"), c.get("own"),
          c.get("groups"), "dl" if c.get("by_deadline") else "", "cap" if c.get("capped") else "",
          "chk" if c.get("checked") else "", "emp" if c.get("emptied") else "", "|rounds",
          pf.get("rounds"), pc.get("rounds"), rt.get("rounds"), "|T2",
          round(pf.get("T2") or 0, 3), round(pc.get("T2") or 0, 3), round(rt.get("T2") or 0, 3), "|own/fr",
          pc.get("deleted_own"), pc.get("deleted_fr"), "|T0", rt.get("T0"), rt.get("shorts"), rt.get("err"))
