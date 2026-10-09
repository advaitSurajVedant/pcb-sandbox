"""Write eval/suites/dev-v2.json (dev-v2) from the builder's real-board list. Run once; then frozen.

Candidates: the ids of data/manifests/dev-v2.json, in that order (builder pcb-c6x: 64 boards from the approved dev
pool ~/pcb-data/pcbench, program.md "Approved by you (2026-10-08)"; tiers A-D, 10 marked `guards`). Source =
data/boards/<id>/input.kicad_pcb (+ .kicad_pro): the pool has no routed copper, so the builder's files are already
unrouted inputs (KiCad 5 originals upgraded and resaved with pcbnew 9.0.8). Each source's sha256 must equal both
`sha256_input` in data/manifest.jsonl and its line in data/manifests/dev-v2.SHA256SUMS.

The build is the dev-v1 build (eval.suites.build.make_case: KiCad 9.0.8 resave, then strip copper and teardrops),
but the resaved copy is NOT a reference solution: every board has `"reference": false`, so the copy check is off
and no reference tiers exist. `copper_stripped` counts the tracks, arcs and vias the strip removed (0 expected).

Family = the author repository (`github:<owner>/<repo>` from manifest.jsonl `author_repo`), the same form as the
dev-v1 GitHub families, so scoreboard/tools/family_split.py counts every dev-v2 board as real and no repository is
split. `level` (tierA-D) and `pool_role` (guard or informative) are copied from the builder and never used by
metrics.

Selection rule (dev-v1's, except the input-error rule):
- the build is deterministic: building the case twice gives the same reference and input sha256;
- every input DRC error under metrics.POLICY (eval.metrics.required_connections) is of a FIXED_INPUT_ERRORS type.
  dev-v1 demanded 0 input errors; here that keeps 25 of 64 boards, because many real boards ship with errors in
  their footprints (overlapping or malformed courtyards, solder mask webs between fine-pitch pads, pad drills
  outside the board's hole range). On a stripped input these name only pads and footprints, which T0 keeps
  identical in every routed board and legal completion never prunes (it deletes tracks, arcs, vias and zone
  fills), so both sides of a paired comparison carry the same errors. They are recorded per board
  (stats.input_errors, stats.input_error_types): T3 on such a board includes them and clean_pass is out of reach
  for every router, so the board can move T2-based gains but not the "becomes clean" rule. invalid_outline is not
  fixed: KiCad cannot check copper against a broken board edge, so those boards are excluded;
- not a duplicate of a kept board (same input sha256);
- family disjoint from smoke-v1 and dev-v1, and no test-set source (~/pcb-data/holdout, /srv/pcb-test);
any candidate that fails is listed under `excluded` with its reason. pcbench is not excluded here (unlike
make_dev.EXCLUDED_SOURCES): the human approved it as the dev pool on 2026-10-08.

Sources live under data/ (git-ignored, builder-owned); the manifest stores absolute paths so a release worktree
reads the main tree's files. Every run verifies every hash and fails closed if a source changed.

CLI: python3 -m eval.suites.make_dev2   (prints one JSON line with the manifest sha256)
"""
from __future__ import annotations

import json
import shutil
import tempfile
from pathlib import Path

from eval import metrics, sexpr
from eval.suites import build

DATA = build.ROOT / "data"
LIST = "dev-v2"
NAME = "dev-v2"
TEST_SETS = ("holdout", "/srv/pcb-test")  # program.md: hidden test, never a dev source
# Input DRC error types that name only pads and footprints on a stripped board (docstring)
FIXED_INPUT_ERRORS = frozenset({"courtyards_overlap", "malformed_courtyard", "solder_mask_bridge",
                                "drill_out_of_range"})
BUDGET = {"wall_s_per_board": 300, "seeds_if_stochastic": 3,
          "note": "same for champion and candidate; one board at a time on the referee machine"}


def family(row: dict) -> str:
    owner, repo = row["author_repo"].rstrip("/").split("/")[-2:]
    return f"github:{owner}/{repo}"


def sums(data: Path = DATA) -> dict[str, str]:
    out = {}
    for line in (data / "manifests" / f"{LIST}.SHA256SUMS").read_text().splitlines():
        if line.strip():
            h, rel = line.split(None, 1)
            out[rel.strip()] = h
    return out


def candidates(data: Path = DATA) -> list[dict]:
    rows = {}
    for line in (data / "manifest.jsonl").read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            rows[r["id"]] = r
    lst = json.loads((data / "manifests" / f"{LIST}.json").read_text())
    ids = lst["ids"]
    if len(ids) != len(set(ids)):
        raise build.SuiteError("duplicate candidate ids")
    guards = set(lst.get("guards", []))
    return [rows[i] | {"pool_role": "guard" if i in guards else "informative"} for i in ids]


def copper_count(pcb: Path) -> int:
    tree = sexpr.parse_file(pcb)
    return sum(1 for c in tree[1:] if sexpr.head(c) in ("segment", "arc", "via"))


def make(out_root=None, data: Path = DATA, manifest_out=None) -> dict:
    root = Path(out_root) if out_root else build.OUT / NAME
    if root.exists():
        shutil.rmtree(root)
    used = {b["family"] for s in ("smoke", "dev") for b in build.load(s)["boards"]}
    checksums = sums(data)
    boards, excluded, seen = [], [], {}
    for r in candidates(data):
        bid, fam = r["id"], family(r)
        src = data / "boards" / bid / "input.kicad_pcb"
        if fam in used:
            raise build.SuiteError(f"{bid}: family {fam} is in smoke-v1 or dev-v1")
        if any(x in (r["source_url"] + r["author_repo"] + str(src.resolve())).lower() for x in TEST_SETS):
            raise build.SuiteError(f"{bid}: test-set source {r['source_url']}")
        h = build.sha256(src)
        if h != r["sha256_input"] or h != checksums.get(f"{bid}/input.kicad_pcb"):
            raise build.SuiteError(f"{bid}: source differs from manifest.jsonl sha256_input or {LIST}.SHA256SUMS")
        made = build.make_case(src, root / bid)
        with tempfile.TemporaryDirectory(prefix="dev2-again-") as td:
            again = build.make_case(src, Path(td))
        req = metrics.required_connections(root / bid / "input.kicad_pcb")
        ish = made["input_sha256"][".kicad_pcb"]
        if (again["reference_sha256"], again["input_sha256"]) != (made["reference_sha256"], made["input_sha256"]):
            excluded.append({"id": bid, "reason": "build not deterministic (KiCad gives items without a uuid "
                                                  "a random one on load)"})
        elif set(req["input_error_types"]) - FIXED_INPUT_ERRORS:
            excluded.append({"id": bid, "reason": f"input DRC errors {req['input_error_types']}"})
        elif ish in seen:
            excluded.append({"id": bid, "reason": f"duplicate input of {seen[ish]}"})
        else:
            seen[ish] = bid
            boards.append({"id": bid, "level": r["level"], "family": fam, "pool_role": r["pool_role"],
                           "source": str(src), "source_url": r["source_url"], "license": r["license"],
                           "source_sha256": build.file_hashes(src), "reference_sha256": made["reference_sha256"],
                           "input_sha256": made["input_sha256"], "reference": False,
                           "stats": made["stats"] | {"required": req["required"],
                                                     "input_errors": req["input_errors"],
                                                     "input_error_types": req["input_error_types"],
                                                     "copper_stripped": copper_count(root / bid /
                                                                                     "reference.kicad_pcb")}})
    m = {"suite": NAME, "version": NAME, "role": "dev", "evaluator": "e5", "kicad": "9.0.8",
         "budget": BUDGET,
         "build": f"python3 -m eval.suites.build {NAME} (KiCad 9.0.8 resave of the unrouted source; input = "
                  "eval.geom.strip_copper of it + its project files; the resave is not a reference solution)",
         "selection": "eval/suites/make_dev2.py docstring",
         "candidates": [f"data/manifests/{LIST}.json", f"data/manifests/{LIST}.SHA256SUMS"],
         "excluded": excluded, "boards": boards}
    out = Path(manifest_out) if manifest_out else build.manifest_path(NAME)
    out.write_text(json.dumps(m, indent=1) + "\n")
    return m


if __name__ == "__main__":
    mf = make()
    levels: dict[str, int] = {}
    for b in mf["boards"]:
        levels[b["level"]] = levels.get(b["level"], 0) + 1
    print(json.dumps({"boards": len(mf["boards"]), "excluded": len(mf["excluded"]), "levels": levels,
                      "families": len({b["family"] for b in mf["boards"]}),
                      "guards": sum(b["pool_role"] == "guard" for b in mf["boards"]),
                      "with_input_errors": sum(b["stats"]["input_errors"] > 0 for b in mf["boards"]),
                      "copper_stripped": sum(b["stats"]["copper_stripped"] for b in mf["boards"]),
                      "sha256": build.sha256(build.manifest_path(NAME))}))
