"""pcb-c6x step 3: from scored.jsonl + screen.jsonl build data/boards/pcbench__*, manifest lines, dev-v2.json, SHA256SUMS.
Keep: T0 ok for both routers; informative (routers differ or neither clean) + up to 10 easy guards (both clean, tie).
Prints one JSON summary with counts per reject reason."""
import collections
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
C = ROOT / "runs/builder/c6x"
rows = {}
for ln in (C / "scored.jsonl").read_text().splitlines():
    r = json.loads(ln)
    rows[r["board"]] = r
scr = {}
for ln in (C / "screen.jsonl").read_text().splitlines():
    r = json.loads(ln)
    scr[r["board"]] = r
idx = {}
for ln in (Path.home() / "pcb-data/pcbench/index.tsv").read_text().splitlines()[1:]:
    f = ln.split("\t")
    idx[f[0]] = {"license": f[9], "source_cad": f[10], "repo": f[11]}

rej = collections.Counter()
keep, guards = [], []
for b, r in rows.items():
    fr, v = r.get("fr", {}), r.get("v19", {})
    if "err" in fr or "err" in v:
        rej["route_or_score_error"] += 1
        continue
    if not (fr.get("T0") and v.get("T0")):
        rej["T0_false"] += 1
        continue
    same_clean = fr.get("clean") and v.get("clean")
    if same_clean:
        guards.append(b)
    else:
        keep.append(b)
rej["dup_footprint_uuid_prefilter"] = sum(1 for x in (C / "pool.jsonl").read_text().splitlines() if json.loads(x).get("dup", 0) > 0)
guards = guards[:10] if len(guards) > 10 else guards
rej["easy_guard_over_10"] = sum(1 for r in rows.values() if r.get("fr", {}).get("clean") and r.get("v19", {}).get("clean")) - len(guards) - \
    sum(1 for b, r in rows.items() if not (r["fr"].get("T0") and r["v19"].get("T0")) and False)
final = sorted(keep + guards)
out_dir = ROOT / "data/boards"
man = []
sums = []
ids = []
repos = {}
for b in final:
    bid = "pcbench__" + b
    ids.append(bid)
    d = out_dir / bid
    d.mkdir(parents=True, exist_ok=True)
    src = C / "b" / b
    shutil.copyfile(src / "input2.kicad_pcb", d / "input.kicad_pcb")
    if (src / "input2.kicad_pro").exists():
        shutil.copyfile(src / "input2.kicad_pro", d / "input.kicad_pro")
    sha = hashlib.sha256((d / "input.kicad_pcb").read_bytes()).hexdigest()
    s, m = scr[b], idx[b]
    man.append({"id": bid, "source_url": m["repo"], "license": m["license"], "kicad_version": "9.0",
                "sha256_input": sha, "copper_layers": s["layers"], "routable_nets": s["nets"], "level": "tier" + s["tier"],
                "family": "pcbench", "source_cad": m["source_cad"], "author_repo": s["author_repo"],
                "role": "guard" if b in guards else "informative", "area_cm2": s["area_cm2"],
                "note": "reference copper not available; unrouted input resaved twice with pcbnew 9.0.8"})
    sums.append(f"{sha}  {bid}/input.kicad_pcb")
    repos.setdefault("github:" + s["author_repo"].replace("https://github.com/", ""), {"license": m["license"], "boards": 0})["boards"] += 1
existing = {json.loads(x)["id"] for x in (ROOT / "data/manifest.jsonl").read_text().splitlines() if x.strip()}
with open(ROOT / "data/manifest.jsonl", "a") as f:
    for m in man:
        if m["id"] not in existing:
            f.write(json.dumps(m) + "\n")
(ROOT / "data/manifests/dev-v2.json").write_text(json.dumps({"name": "dev-v2", "ids": ids, "repos": repos,
                                                              "guards": ["pcbench__" + g for g in guards]}, indent=1) + "\n")
(ROOT / "data/manifests/dev-v2.SHA256SUMS").write_text("\n".join(sums) + "\n")
tiers = collections.Counter(scr[b]["tier"] for b in final)
print(json.dumps({"n": len(final), "informative": len(keep), "guards": len(guards), "tiers": dict(tiers), "repos": len(repos),
                  "reject": dict(rej)}))
