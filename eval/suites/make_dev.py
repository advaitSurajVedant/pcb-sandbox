"""Write eval/suites/dev.json (dev-v1) from the builder's synthetic and GitHub boards. Run once; then frozen.

Candidates: every id in data/manifests/synth-v0.json (family synth-planted-v0, levels L0-L2, planted solutions
from scripts/synth/planted.py) and data/manifests/github-v0.json (families github:<owner>/<repo>, real routed
boards cloned by pcb-vlw), in that order. Source = data/boards/<id>/reference.kicad_pcb (+ .kicad_pro), whose
sha256 must equal `sha256_reference` in data/manifest.jsonl. The builder's ids, levels, families, licenses and
source URLs are copied from data/manifest.jsonl; `level` is informational and never used by metrics.

Selection rule (pcb-lp6 survey: runs/referee/survey-dev.jsonl):
- the build is deterministic: building the case twice gives the same reference and input sha256 (KiCad gives
  items that lack a uuid, e.g. footprint properties it adds on load, a random one; such a board could never be
  rebuilt to its recorded hashes);
- eval.sexpr parses the board and the stripped input has 0 DRC errors under metrics.POLICY;
- not a duplicate of a kept board (same input sha256);
- family disjoint from smoke-v1 (eval/suites/smoke.json) and no test-set source (program.md exclusions);
any candidate that fails is listed under `excluded` with its reason.
Known shortfall: the GitHub harvest gave 7 boards from 4 repos (target was 20+), so 90 of 97 boards are one
synthetic family. The 3 GitHub boards rejected only for reference DRC errors (github-v0-t3only.json) are not
candidates: their clones were deleted and the pcb-vlw rule keeps them out.

Sources live under data/ (git-ignored, builder-owned); the manifest stores absolute paths so a release worktree
reads the main tree's files. Every run verifies every hash and fails closed if a source changed.

CLI: python3 -m eval.suites.make_dev   (prints one JSON line with the manifest sha256)
"""
from __future__ import annotations

import json
import shutil
import tempfile
from pathlib import Path

from eval import metrics
from eval.suites import build

DATA = build.ROOT / "data"
LISTS = ("synth-v0", "github-v0")
EXCLUDED_SOURCES = ("pcbworld", "pcbench")  # program.md "Test-set exclusions"
BUDGET = {"wall_s_per_board": 300, "seeds_if_stochastic": 3,
          "note": "same for champion and candidate; one board at a time on the referee machine"}


def candidates(data: Path = DATA) -> list[dict]:
    rows = {}
    for line in (data / "manifest.jsonl").read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            rows[r["id"]] = r
    ids = [i for name in LISTS for i in json.loads((data / "manifests" / f"{name}.json").read_text())["ids"]]
    if len(ids) != len(set(ids)):
        raise build.SuiteError("duplicate candidate ids")
    return [rows[i] for i in ids]


def make(out_root=None, data: Path = DATA, manifest_out=None) -> dict:
    root = Path(out_root) if out_root else build.OUT / "dev"
    if root.exists():
        shutil.rmtree(root)
    smoke_families = {b["family"] for b in build.load("smoke")["boards"]}
    boards, excluded, seen = [], [], {}
    for r in candidates(data):
        bid, fam = r["id"], r["family"]
        src = data / "boards" / bid / "reference.kicad_pcb"
        if fam in smoke_families:
            raise build.SuiteError(f"{bid}: family {fam} is in smoke-v1")
        if any(x in (r["source_url"] + fam).lower() for x in EXCLUDED_SOURCES):
            raise build.SuiteError(f"{bid}: test-set source {r['source_url']}")
        if build.sha256(src) != r["sha256_reference"]:
            raise build.SuiteError(f"{bid}: source differs from data/manifest.jsonl sha256_reference")
        made = build.make_case(src, root / bid)
        with tempfile.TemporaryDirectory(prefix="dev-again-") as td:
            again = build.make_case(src, Path(td))
        req = metrics.required_connections(root / bid / "input.kicad_pcb")
        ish = made["input_sha256"][".kicad_pcb"]
        if (again["reference_sha256"], again["input_sha256"]) != (made["reference_sha256"], made["input_sha256"]):
            excluded.append({"id": bid, "reason": "build not deterministic (KiCad gives items without a uuid "
                                                  "a random one on load)"})
        elif req["input_errors"]:
            excluded.append({"id": bid, "reason": f"input DRC errors {req['input_error_types']}"})
        elif ish in seen:
            excluded.append({"id": bid, "reason": f"duplicate input of {seen[ish]}"})
        else:
            seen[ish] = bid
            boards.append({"id": bid, "level": r["level"], "family": fam, "source": str(src),
                           "source_url": r["source_url"], "license": r["license"],
                           "source_sha256": build.file_hashes(src), "reference_sha256": made["reference_sha256"],
                           "input_sha256": made["input_sha256"], "reference": True,
                           "stats": made["stats"] | {"required": req["required"]}})
    m = {"suite": "dev", "version": "dev-v1", "role": "dev", "evaluator": "e2", "kicad": "9.0.8",
         "budget": BUDGET,
         "build": "python3 -m eval.suites.build dev (KiCad 9.0.8 resave of the source = reference; "
                  "input = eval.geom.strip_copper of the reference + its project files)",
         "selection": "eval/suites/make_dev.py docstring",
         "candidates": [f"data/manifests/{n}.json" for n in LISTS], "excluded": excluded, "boards": boards}
    out = Path(manifest_out) if manifest_out else build.manifest_path("dev")
    out.write_text(json.dumps(m, indent=1) + "\n")
    return m


if __name__ == "__main__":
    mf = make()
    fams: dict[str, int] = {}
    for b in mf["boards"]:
        fams[b["family"]] = fams.get(b["family"], 0) + 1
    print(json.dumps({"boards": len(mf["boards"]), "excluded": len(mf["excluded"]), "families": fams,
                      "sha256": build.sha256(build.manifest_path("dev"))}))
