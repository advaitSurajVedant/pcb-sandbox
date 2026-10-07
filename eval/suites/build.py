"""Suite manifests: build the frozen inputs of a suite and verify every hash (fail closed).

A manifest eval/suites/<name>.json lists, per board, the routed source board (sha256 of it and of its project
files), the sha256 of its normalized copy (the reference solution, used by the copy check) and of the input
built from it. Building: (1) normalize = load + save with KiCad 9.0.8 (eval.kicad_py "resave"), so the files
are in the pinned KiCad's native form and a router that loads and saves with pcbnew changes nothing the
integrity check sees (raw demos lose e.g. `plotinvisibletext` and hidden fab texts on save); (2) input =
eval.geom.strip_copper (tracks, arcs, vias and zone fills removed; zone outlines kept) and teardrop zones
removed (KiCad stores teardrops as zones with `(attr (teardrop ...))`; they are routing copper and mark where
the reference's tracks met the pads) + eval.sexpr.dump of the normalized board, with the normalized
.kicad_pro (and any .kicad_dru) next to it. A router may therefore not add teardrops in e1 (integrity).

materialize(name) -> list of {id, level, input, reference, stats}; files go to runs/suites/<name>/<id>/
{input,reference}.kicad_{pcb,pro,dru}. Any hash mismatch raises SuiteError: never evaluate on a changed suite.
survey(paths) -> per-board facts used to select a suite (parse, stats, input DRC errors, reference tiers).

CLI: python3 -m eval.suites.build <name>                    build + verify, one JSON line
     python3 -m eval.suites.build --survey <out.jsonl> <pcb>...  survey candidate source boards
"""
from __future__ import annotations

import hashlib
import json
import shutil
import tempfile
import time
from pathlib import Path

from eval import geom, sexpr

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / "runs" / "suites"
PROJECT_EXTS = (".kicad_pro", ".kicad_dru")


class SuiteError(RuntimeError):
    pass


def sha256(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def manifest_path(name) -> Path:
    """eval/suites/<name>.json, or `name` itself if it is a path to a .json file (tests)."""
    return Path(name) if str(name).endswith(".json") else HERE / f"{name}.json"


def load(name: str) -> dict:
    return json.loads(manifest_path(name).read_text())


def file_hashes(pcb: Path) -> dict[str, str]:
    """sha256 of the board and of each same-stem project file that exists."""
    out = {".kicad_pcb": sha256(pcb)}
    for ext in PROJECT_EXTS:
        p = pcb.with_suffix(ext)
        if p.exists():
            out[ext] = sha256(p)
    return out


def is_teardrop(zone) -> bool:
    return any(sexpr.children(a, "teardrop") for a in sexpr.children(zone, "attr"))


def strip_teardrops(tree) -> int:
    """Remove top-level teardrop zones in place; returns how many."""
    n = len(tree)
    tree[:] = [c for c in tree if not (sexpr.head(c) == "zone" and is_teardrop(c))]
    return n - len(tree)


def stats(tree) -> dict:
    """Size facts for a board tree (copper layers, footprints, pads, nets with >= 2 pads)."""
    lay = sexpr.find(tree, "layers")
    cu = [str(c[1]) for c in (lay[1:] if lay else []) if isinstance(c, list) and len(c) > 1
          and str(c[1]).endswith(".Cu")]
    pads = geom.pads(tree)
    per_net: dict[str, int] = {}
    for p in pads:
        if p.net:
            per_net[p.net] = per_net.get(p.net, 0) + 1
    return {"copper_layers": len(cu), "footprints": len(sexpr.children(tree, "footprint")), "pads": len(pads),
            "nets": sum(1 for n in per_net.values() if n >= 2), "zones": len(sexpr.children(tree, "zone"))}


def make_case(src: Path, out: Path) -> dict:
    """Write out/reference.* (source normalized by KiCad) and out/input.* (stripped reference); return hashes."""
    from eval import kicad_py

    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("*.kicad_*"):
        f.unlink()
    ref = out / "reference.kicad_pcb"
    with tempfile.TemporaryDirectory(prefix="suite-") as td:  # KiCad writes no project when loading read-only dirs
        tmp = Path(td) / "source.kicad_pcb"
        shutil.copyfile(src, tmp)
        for ext in PROJECT_EXTS:
            if src.with_suffix(ext).exists():
                shutil.copyfile(src.with_suffix(ext), tmp.with_suffix(ext))
        kicad_py.run("resave", tmp, ref)
    if src.with_suffix(".kicad_pro").exists() and not ref.with_suffix(".kicad_pro").exists():
        raise SuiteError(f"KiCad wrote no project file for {src}")
    ref.with_suffix(".kicad_prl").unlink(missing_ok=True)
    if src.with_suffix(".kicad_dru").exists():
        shutil.copyfile(src.with_suffix(".kicad_dru"), ref.with_suffix(".kicad_dru"))
    tree = sexpr.parse_file(ref)
    geom.strip_copper(tree)
    teardrops = strip_teardrops(tree)
    st = stats(tree) | {"teardrops_removed": teardrops}
    (out / "input.kicad_pcb").write_text(sexpr.dump(tree) + "\n")
    for ext in PROJECT_EXTS:
        if ref.with_suffix(ext).exists():
            shutil.copyfile(ref.with_suffix(ext), out / f"input{ext}")
    return {"reference_sha256": file_hashes(ref), "input_sha256": file_hashes(out / "input.kicad_pcb"),
            "stats": st}


def _check(want: dict, got: dict, what: str) -> None:
    if want != got:
        bad = sorted(k for k in set(want) | set(got) if want.get(k) != got.get(k))
        raise SuiteError(f"{what}: sha256 mismatch for {bad}")


def materialize(name: str, out_root=None) -> list[dict]:
    """Build (or reuse) every board of suite `name` and verify source and input hashes."""
    m = load(name)
    root = Path(out_root) if out_root else OUT / m["suite"]
    cases = []
    for b in m["boards"]:
        src = Path(b["source"])
        if not src.exists():
            raise SuiteError(f"{b['id']}: source missing: {src}")
        _check(b["source_sha256"], file_hashes(src), f"{b['id']} source")
        d = root / b["id"]
        inp, ref = d / "input.kicad_pcb", d / "reference.kicad_pcb"
        if not (inp.exists() and ref.exists() and file_hashes(inp) == b["input_sha256"]
                and file_hashes(ref) == b["reference_sha256"]):
            make_case(src, d)
        _check(b["reference_sha256"], file_hashes(ref), f"{b['id']} reference")
        _check(b["input_sha256"], file_hashes(inp), f"{b['id']} input")
        cases.append({"id": b["id"], "level": b.get("level"), "input": str(inp),
                      "reference": str(ref) if b.get("reference", True) else None,
                      "stats": b.get("stats", {})})
    return cases


def survey(paths, out_jsonl, work=None) -> list[dict]:
    """Facts for choosing suite boards: parseable, stats, input errors under metrics.POLICY, reference tiers."""
    from eval import metrics

    work = Path(work) if work else OUT / "_survey"
    rows = []
    with open(out_jsonl, "w") as f:
        for p in map(Path, paths):
            t0 = time.time()
            row: dict = {"source": str(p), "bytes": p.stat().st_size}
            try:
                row["source_sha256"] = file_hashes(p)
                d = work / p.stem.replace(" ", "_")
                made = make_case(p, d)
                row.update(made)
                req = metrics.required_connections(d / "input.kicad_pcb")
                row.update({k: req[k] for k in ("required", "required_partitioned", "input_errors",
                                                 "input_error_types")})
                t = metrics.tiers(d / "input.kicad_pcb", d / "reference.kicad_pcb")
                row["reference_tiers"] = {k: t[k] for k in ("T0_integrity_ok", "T1_shorts", "T2_legal_completion",
                                                            "T3_drc_errors", "T5_wl_ratio", "T5_vias",
                                                            "clean_pass", "flags")}
                row["reference_error_types"] = t["detail"].get("error_types")
            except Exception as e:  # survey only: record and continue
                row["error"] = f"{type(e).__name__}: {e}"[:300]
            row["survey_s"] = round(time.time() - t0, 1)
            rows.append(row)
            f.write(json.dumps(row) + "\n")
            f.flush()
    return rows


if __name__ == "__main__":
    import sys

    a = sys.argv[1:]
    if a and a[0] == "--survey":
        rs = survey(a[2:], a[1])
        print(json.dumps({"surveyed": len(rs), "errors": [r["source"] for r in rs if "error" in r],
                          "clean_reference": sum(bool(r.get("reference_tiers", {}).get("clean_pass")) for r in rs)}))
    else:
        cs = materialize(a[0])
        print(json.dumps({"suite": a[0], "boards": len(cs), "manifest_sha256": sha256(manifest_path(a[0])),
                          "out": str(OUT / a[0])}))
