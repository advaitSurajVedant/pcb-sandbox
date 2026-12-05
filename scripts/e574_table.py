"""E574 step 1: offline table. Per E292 board: kept layout's opens in every stored joint-search-v5 run (band),
E292 layouts' opens sorted, best 3, repeats, P0/shorts of best, files on disk. Informational.
usage: python3 scripts/e574_table.py  -> runs/e574/table.md, runs/e574/band.json, prints the CALL."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import autopsy  # noqa: E402

E292 = ROOT / "runs/builder/e292/full"
OUT = ROOT / "runs/e574"
RUNS = [("e9-r1", "joint-search-v5-place-v2-rs-e9-pin34-r1", "place-v2-rs"),
        ("e9-r2", "joint-search-v5-place-v2-rs-e9-pin34-r2", "place-v2-rs"),
        ("e9-r3", "joint-search-v5-place-v2-rs-e9-pin34-r3", "place-v2-rs"),
        ("e10", "joint-search-v5-place-v2-rs2-e10-pin34-r1", "place-v2-rs2"),
        ("e11", "joint-search-v5-place-v2-rs2-e11-pin37-r1", "place-v2-rs2"),
        ("e12", "joint-search-v5-place-v2-rs2-e12-pin40-r1", "place-v2-rs2")]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def opens(routed, placed):
    a = autopsy.autopsy(str(routed), str(placed))
    o = a["opens"]
    return o if isinstance(o, int) else len(o or [])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = [json.loads(l) for l in open(E292 / "rows.jsonl")]
    boards = sorted({r["board"] for r in rows})
    res = {}
    for b in boards:
        band = {}
        for tag, run, suite in RUNS:
            d = ROOT / "runs/eval" / run / suite / b
            if (d / "routed.kicad_pcb").is_file() and (d / "placed.kicad_pcb").is_file():
                try:
                    band[tag] = opens(d / "routed.kicad_pcb", d / "placed.kicad_pcb")
                except Exception as e:  # noqa
                    band[tag] = "err"
        kept_sha = sha(ROOT / "runs/eval" / RUNS[-1][1] / RUNS[-1][2] / b / "placed.kicad_pcb")
        rb = [r for r in rows if r["board"] == b]
        ok = [r for r in rb if r["status"] == "ok"]
        first = {r["sha"]: r["i"] for r in ok}
        same = [r["i"] for r in rb if r.get("sha") == kept_sha]
        legal = [r for r in ok if r.get("P0") and r.get("shorts") == 0]
        legal.sort(key=lambda r: (r["opens"], r["drc_errors"]))
        nums = [v for v in band.values() if isinstance(v, int)]
        lo, hi = (min(nums), max(nums)) if nums else (None, None)
        best = legal[0] if legal else None
        files = [r["i"] for r in ok if (E292 / b / str(r["i"]) / "placed.kicad_pcb").is_file()]
        res[b] = {"band": band, "lo": lo, "hi": hi, "kept_in_e292": same,
                  "layouts": sorted((r["opens"], r["i"]) for r in ok), "ndup": len(rb) - len(ok),
                  "best3": [(r["i"], r["variant"], r["opens"]) for r in legal[:3]],
                  "best_P0": best and best["P0"], "best_shorts": best and best["shorts"],
                  "lead": (lo - best["opens"]) if best and lo is not None else None,
                  "files": len(files)}
    json.dump(res, open(OUT / "band.json", "w"), indent=1)
    lines = ["# E574 step 1 table (informational)", "",
             "Kept = joint-search-v5 (champion on place-v2-rs2, e14 bar), runs e9 r1-3 (rs, pin34), e10 (pin34), e11 (pin37), e12 (pin40).",
             "E292 layouts: Router v40, one run each; dup = same placed file as an earlier layout, routed once (no repeat spread exists).",
             "lead = band low - best legal E292 layout opens. ROOM needs lead >= 2; NOISE: lead inside band (lead <= band width... see below).", ""]
    room = noise = 0
    for b, r in res.items():
        width = (r["hi"] - r["lo"]) if r["lo"] is not None else None
        inside = r["lead"] is not None and r["lead"] < 2
        room += (r["lead"] is not None and r["lead"] >= 2)
        noise += inside
        lines += ["## " + b, "- kept opens per run: %s (band %s-%s)" % (r["band"], r["lo"], r["hi"]),
                  "- E292 opens sorted (opens,id): %s; dup rows %d; kept layout identical to E292 ids %s" % (r["layouts"], r["ndup"], r["kept_in_e292"]),
                  "- best3 (id,variant,opens): %s; P0 %s shorts %s; lead %s; layout files on disk %d/%d ok" % (
                      r["best3"], r["best_P0"], r["best_shorts"], r["lead"], r["files"], len(r["layouts"]))]
    lines += ["", "ROOM boards (lead>=2): %d/8; inside-band boards (lead<2): %d/8" % (room, noise)]
    (OUT / "table.md").write_text("\n".join(lines) + "\n")
    print(json.dumps({"room": room, "inside": noise, "leads": {b[:12]: r["lead"] for b, r in res.items()},
                      "band": {b[:12]: [r["lo"], r["hi"]] for b, r in res.items()}}))


main()
