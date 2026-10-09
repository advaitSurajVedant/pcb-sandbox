"""pcb-512 step 4. usage: python3 scripts/place_canon.py canon|t0|drc [--limit N]
canon: keep input/reference as *.orig.kicad_pcb, resave through pcbnew (no geometry edit). Idempotent.
t0:    metrics.tiers(canonical reference, routed/B/out.kicad_pcb) -> runs/builder/pl/t0_canon.jsonl
drc:   kicad-cli drc on canonical reference; count courtyards_overlap items naming a free part
       -> runs/builder/pl/p0_vs_drc.jsonl (resumable). Prints counts only."""
import json
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
PL = R / "runs/builder/pl"
boards = sorted(p.name for p in PL.iterdir()
                if p.is_dir() and (p / "reference.kicad_pcb").exists() and (p / "fixed.json").exists())


def done(f):
    return {json.loads(ln)["board"] for ln in open(f)} if Path(f).exists() else set()


def canon(b):
    from eval import kicad_py
    d = PL / b
    for n in ("input", "reference"):
        orig = d / f"{n}.orig.kicad_pcb"
        if not orig.exists():
            shutil.copy2(d / f"{n}.kicad_pcb", orig)
        kicad_py.run("resave", orig, d / f"{n}.kicad_pcb")
    return {"board": b, "ok": True}


def fixpro(b):
    """restore the project files the first resave lost: pcbnew writes <dst>.kicad_pro from <src>.kicad_pro."""
    import tempfile
    from eval import kicad_py
    d = PL / b
    src = Path.home() / "pcb-data/pcbench" / b / "unrouted.kicad_pcb"
    with tempfile.TemporaryDirectory(dir=PL) as t:
        kicad_py.run("resave", src, Path(t) / "reference.kicad_pcb")
        for ext in (".kicad_pro", ".kicad_prl"):
            for n in ("input", "reference"):
                if (Path(t) / f"reference{ext}").exists():
                    shutil.copyfile(Path(t) / f"reference{ext}", d / f"{n}{ext}")
    return {"board": b, "ok": True}


def drc(b):
    d = PL / b
    out = d / "drc.json"
    subprocess.run(["taskset", "-c", "8-15,24-31", str(R / "tools/kicad-cli"), "pcb", "drc", "--format", "json",
                    "--severity-all", "-o", str(out), str(d / "reference.kicad_pcb")],
                   capture_output=True, timeout=300)
    fixed_refs = {f["ref"] for f in json.load(open(d / "fixed.json"))["fixed"]}
    j = json.load(open(out))
    n = tot = 0
    for v in j.get("violations", []):
        if v.get("type") != "courtyards_overlap":
            continue
        tot += 1
        rr = []
        for it in v.get("items", []):
            m = re.search(r"Footprint (\S+)", it.get("description", ""))
            if m:
                rr.append(m.group(1))
        if not rr or any(r not in fixed_refs for r in rr):
            n += 1
    p0 = {}
    for ln in open(PL / "p0.jsonl"):
        r = json.loads(ln)
        p0[r["board"]] = r["pass"]
    return {"board": b, "place_p0": p0.get(b), "kicad_free_overlaps": n, "kicad_overlaps_total": tot}


def t0(b):
    from eval import metrics
    d = PL / b
    r = metrics.tiers(d / "reference.kicad_pcb", PL / "routed" / b / "out.kicad_pcb", None, d / "reference.kicad_pcb")
    ok = r["T0_integrity_ok"]
    return {"board": b, "T0": ok, "T1": r["T1_shorts"], "T2": r["T2_legal_completion"],
            "diffs": [] if ok else r["detail"]["integrity"]["first_diffs"]}


mode = sys.argv[1]
lim = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 10 ** 9
if mode == "t0":
    todo = [b for b in boards if (PL / "routed" / b / "out.kicad_pcb").exists()]
    outf, fn = PL / "t0_canon.jsonl", t0
elif mode == "drc":
    todo, outf, fn = boards, PL / "p0_vs_drc.jsonl", drc
elif mode == "fixpro":
    todo, outf, fn = boards, PL / "fixpro.jsonl", fixpro
else:
    todo, outf, fn = boards, PL / "canon.jsonl", canon
d0 = done(outf)
todo = [b for b in todo if b not in d0][:lim]


def safe(b):
    try:
        return fn(b)
    except Exception as e:
        return {"board": b, "error": str(e)[:200]}


with ThreadPoolExecutor(8) as ex, open(outf, "a") as fh:
    for row in ex.map(safe, todo):
        fh.write(json.dumps(row) + "\n")
        fh.flush()
rows = [json.loads(ln) for ln in open(outf)]
print(json.dumps({"mode": mode, "rows": len(rows), "errors": sum("error" in r for r in rows), "of": len(boards)}))
