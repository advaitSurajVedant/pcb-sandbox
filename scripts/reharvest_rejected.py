"""Re-run the harvest check with pick_rules on rejected GitHub references (report only; pcb-gv2).
Parent: python3 scripts/reharvest_rejected.py [--limit N] [--deadline S]   (resumable)
Child:  python3 scripts/reharvest_rejected.py --one <id>  -> prints one JSON row on the last line."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_boardset as bb  # noqa: E402
from eval import sexpr  # noqa: E402

ROOT = bb.ROOT
RH = ROOT / "runs" / "builder" / "reharvest"
CLONES = ROOT / "runs" / "tmp" / "clones"
RESULTS = RH / "results.jsonl"
SKIPPED = ROOT / "data" / "manifests" / "github-v0-skipped.json"


def target_ids() -> list[str]:
    return [r["id"] for r in json.loads(SKIPPED.read_text())
            if (r.get("reason_after_refill") or "").startswith("reference not clean_pass")]


def netless_frac(p: Path) -> float | None:
    """Pads without a net / all pads of the input board."""
    try:
        tree = sexpr.parse_file(p)
    except Exception:
        return None
    tot = bad = 0
    for fp in sexpr.children(tree, "footprint") + sexpr.children(tree, "module"):
        for pad in sexpr.children(fp, "pad"):
            tot += 1
            n = sexpr.find(pad, "net")
            if n is None or str(sexpr.atom(n, 1, 0)) in ("0", ""):
                bad += 1
    return round(bad / tot, 4) if tot else None


def tier_fields(t: dict | None) -> dict:
    if not t:
        return {}
    et = (t.get("detail") or {}).get("error_types") or {}
    if isinstance(et, dict):
        et = sorted(et.items(), key=lambda kv: -kv[1] if isinstance(kv[1], (int, float)) else 0)[:5]
    else:
        et = list(et)[:5]
    return {"T0": t.get("T0_integrity_ok"), "T1": t.get("T1_shorts"), "T2": t.get("T2_legal_completion"),
            "T3": t.get("T3_drc_errors"), "error_types": et}


def one(id_: str) -> dict:
    bb.OUT = RH / "boards"
    owner_repo, rel = id_[len("github:"):].split(":", 1)
    owner, name = owner_repo.split("/")
    repo = CLONES / f"{owner}__{name}"
    row = {"id": id_}
    if not repo.exists():
        return row | {"status": "clone_failed"}
    head = bb.git_head(repo)
    row["head"] = head
    p = repo / rel
    if not p.exists():
        return row | {"status": "missing"}
    fam = f"github:{owner}/{name}"
    meta = {"license": bb.repo_license(repo) or "unknown", "family": fam,
            "source_url": f"https://github.com/{owner}/{name}@{head}"}
    short = hashlib.sha1(rel.encode()).hexdigest()[:6]
    bid = f"{owner}__{name}__{bb.slug(p)}"[:70] + "__" + short
    row["bid"] = bid
    row["netless_frac"] = netless_frac(p)
    bb.process.last_tiers = None
    r1, why1 = bb.process(p, bid, dict(meta, orig=p, refill=True))
    row["refill"] = tier_fields(bb.process.last_tiers) | {"why": why1, "rules": dict(bb.process.last_rules)}
    row["rules_source"] = row["refill"]["rules"].get(".kicad_pro", "none")
    row["rules_source_dru"] = row["refill"]["rules"].get(".kicad_dru", "none")
    row["passed_run"] = "refill" if r1 else None
    final = r1
    if not r1:
        bb.process.last_tiers = None
        r2, why2 = bb.process(p, bid, dict(meta, orig=p))
        row["norefill"] = tier_fields(bb.process.last_tiers) | {"why": why2, "rules": dict(bb.process.last_rules)}
        if r2:
            row["passed_run"] = "norefill"
            final = r2
    row["duplicate"] = False
    if final:
        mp = ROOT / "data" / "manifest.jsonl"
        seen = {json.loads(ln)["sha256_reference"] for ln in mp.read_text().splitlines()} if mp.exists() else set()
        row["duplicate"] = final["sha256_reference"] in seen
    row["status"] = "pass" if final else "reject"
    return row


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--one")
    ap.add_argument("--limit", type=int, default=5)
    ap.add_argument("--deadline", type=int, default=540)
    a = ap.parse_args()
    if a.one:
        print(json.dumps(one(a.one), default=str))
        return
    RH.mkdir(parents=True, exist_ok=True)
    done = {json.loads(ln)["id"] for ln in RESULTS.read_text().splitlines()} if RESULTS.exists() else set()
    t0, n = time.time(), 0
    for id_ in target_ids():
        if id_ in done:
            continue
        if n >= a.limit or time.time() - t0 > a.deadline:
            break
        try:
            r = subprocess.run([sys.executable, __file__, "--one", id_], capture_output=True, text=True, timeout=300)
            row = json.loads(r.stdout.strip().splitlines()[-1]) if r.returncode == 0 and r.stdout.strip() else \
                {"id": id_, "status": "reject", "why": "child error: " + r.stderr[-200:]}
        except subprocess.TimeoutExpired:
            row = {"id": id_, "status": "timeout"}
        with RESULTS.open("a") as f:
            f.write(json.dumps(row) + "\n")
        n += 1
        print(id_, row["status"], row.get("rules_source"))
    print(json.dumps({"ran": n, "done": len(done) + n, "of": len(target_ids())}))


if __name__ == "__main__":
    main()
