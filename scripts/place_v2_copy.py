"""pcb-jm6r: copy place-v2's 36 boards (rule B) from runs/builder/pl, witness against work/, write manifest + SUMS.
usage: place_v2_copy.py item0 | copy | witness | write. One JSON summary line; details to runs/builder/place-v2-build/."""
import hashlib
import json
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

R = Path(__file__).resolve().parent.parent
B = R / "runs/builder/place-v2-build"
PL = R / "runs/builder/pl"
WK = B / "work"
OUT = R / "data/boards/placement"
MAN = R / "data/manifests"
FILES = ["input.kicad_pcb", "input.kicad_pro", "reference.kicad_pcb", "reference.kicad_pro", "fixed.json"]
CANDP = MAN / "place-v2-candidates.json"
CAND = json.load(open(CANDP))
IDS = CAND["ids_B"]
BY = {b["id"]: b for b in CAND["boards"]}
U = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def cls(a, b, name):
    if name.endswith(".kicad_pcb"):
        x = [U.sub("U", s) for s in Path(a).read_text().splitlines()]
        y = [U.sub("U", s) for s in Path(b).read_text().splitlines()]
        if sha(a) == sha(b):
            return "equal"
        if x == y:
            return "masked-equal"
        return "sorted-equal" if sorted(x) == sorted(y) else "differs"
    return "equal" if sha(a) == sha(b) else "differs"


def main():
    cmd = sys.argv[1]
    v1 = set(json.load(open(MAN / "place-v1.json"))["ids"])
    if cmd == "item0":
        r = {"pl_missing": [f"{i}/{f}" for i in IDS for f in FILES if not (PL / i / f).exists()],
             "work_missing": [f"{i}/{f}" for i in IDS for f in FILES if not (WK / i / f).exists()],
             "target_exists": [i for i in IDS if (OUT / i).exists()],
             "in_v1": [i for i in IDS if i in v1], "n_ids": len(IDS), "n_unique": len(set(IDS))}
        print(json.dumps({k: (v if isinstance(v, int) else len(v)) for k, v in r.items()}))
        json.dump(r, open(B / "item0.json", "w"), indent=1)
    elif cmd == "copy":
        if any((OUT / i).exists() for i in IDS):
            print(json.dumps({"refused": "target exists"}))
            return
        bad = []
        for i in IDS:
            (OUT / i).mkdir()
            for f in FILES:
                shutil.copyfile(PL / i / f, OUT / i / f)
                if sha(OUT / i / f) != sha(PL / i / f):
                    bad.append(f"{i}/{f}")
        print(json.dumps({"copied": len(IDS) * len(FILES), "sha_mismatch": bad}))
    elif cmd == "witness":
        res = {i: {f: cls(PL / i / f, WK / i / f, f) for f in FILES} for i in IDS}
        json.dump(res, open(B / "witness.json", "w"), indent=1)
        c = Counter(v for r in res.values() for v in r.values())
        cp = Counter((r["input.kicad_pcb"], r["reference.kicad_pcb"]) for r in res.values())
        nonpcb = Counter(v for r in res.values() for f, v in r.items() if not f.endswith(".kicad_pcb"))
        rows = ["\t".join(["id", "footprints", "fixed", "free", "cand_ok"] + [f"{f}_sha12:class" for f in FILES])]
        mism = []
        for i in IDS:
            fx = json.load(open(OUT / i / "fixed.json"))
            nf, nr = len(fx["fixed"]), len(fx["free"])
            ok = nf == BY[i]["fixed"] and nr == BY[i]["free"] and nf + nr == BY[i]["footprints"]
            if not ok:
                mism.append(i)
            rows.append("\t".join([i, str(nf + nr), str(nf), str(nr), str(ok)]
                                  + [f"{sha(OUT / i / f)[:12]}:{res[i][f]}" for f in FILES]))
        (B / "table.tsv").write_text("\n".join(rows) + "\n")
        print(json.dumps({"classes": dict(c), "pcb_pairs": {"/".join(k): v for k, v in cp.items()},
                          "nonpcb": dict(nonpcb), "count_mismatch": mism}))
    elif cmd == "write":
        res = json.load(open(B / "witness.json"))
        sums = [f"{sha(OUT / i / f)}  {i}/{f}" for i in IDS for f in FILES]
        (MAN / "place-v2.SHA256SUMS").write_text("\n".join(sums) + "\n")
        c = Counter(v for r in res.values() for v in r.values())
        boards = [{**BY[i], "witness": res[i]} for i in IDS]
        m = {"name": "place-v2",
             "note": "builder's files; no suite before the Referee's release line",
             "source": "byte copies of runs/builder/pl/<id>/, copied once and pinned by place-v2.SHA256SUMS; not a fresh "
                       "run of the frozen conversion (random ids), compared with one: see witness",
             "witness": {"classes": dict(c), "compared_with": "runs/builder/place-v2-build/work/ (fresh conversion of "
                         "the same sources); .kicad_pcb: lines with every uuid replaced by U; sorted-equal = same set "
                         "of lines in another order and no more"},
             "rule": CAND["rules"]["B"], "ids": IDS, "count": len(IDS), "boards": boards,
             "candidates": CAND["counts"].get("candidates", 104) if isinstance(CAND.get("counts"), dict) else 104,
             "candidates_file": {"path": "data/manifests/place-v2-candidates.json", "sha256": sha(CANDP)},
             "made_by": "not recorded (no run card or README names the script, bead or commit that wrote runs/builder/pl)"}
        json.dump(m, open(MAN / "place-v2.json", "w"), indent=1)
        print(json.dumps({"sums": len(sums), "classes": dict(c), "candidates": m["candidates"]}))


if __name__ == "__main__":
    main()
