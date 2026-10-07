"""Assemble board set v0 from local sources: stripped inputs, references, data/manifest.jsonl, smoke candidates.

Sources: every *.kicad_pcb under /usr/share/kicad/demos (license GPL-2+, tiny_tapeout Apache-2.0; see
/usr/share/doc/kicad-demos/copyright). Network sources are not reachable from the sandbox (api.github.com denied).
Per board: parse both files, strip (scripts/strip_board.py), eval.integrity ok, eval.metrics clean_pass,
<= 4 copper layers, < 10 MB, not a duplicate; failures are listed with a reason in the candidates file.
Level (informational, ref 1.4): L2 if <= 2 layers and <= 10 routable nets... see level_of.

Outputs: data/boards/<id>/{input,reference}.kicad_{pcb,pro,dru}, data/manifest.jsonl,
data/manifests/smoke-candidates-v0.json.   CLI: python3 scripts/build_boardset.py [--demos DIR]
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from eval import integrity, metrics, sexpr  # noqa: E402
from eval.suites import build  # noqa: E402
from strip_board import strip_board  # noqa: E402

DEMOS = Path("/usr/share/kicad/demos")
OUT = ROOT / "data" / "boards"
EXTS = (".kicad_pro", ".kicad_dru")
MAX_BYTES = 10_000_000
DUPLICATES = {"multichannel_mixer-unrouted": "same footprints as multichannel_mixer"}


def level_of(st: dict) -> str:
    n = st["nets"]
    if st["copper_layers"] <= 2:
        return "L2" if n <= 10 else "L3"
    return "L4" if n <= 250 else "L7"


def license_of(path: Path) -> str:
    return "Apache-2.0" if "tiny_tapeout" in path.parts else "GPL-2+"


def slug(p: Path) -> str:
    return p.stem.replace(" ", "_")


def process(p: Path) -> tuple[dict | None, str | None]:
    bid = slug(p)
    if bid in DUPLICATES:
        return None, "duplicate: " + DUPLICATES[bid]
    if p.stat().st_size > MAX_BYTES:
        return None, f"too large ({p.stat().st_size // 10**6} MB): stress suite"
    try:
        ref_tree = sexpr.parse_file(p)
    except Exception as e:
        return None, f"unparseable: {str(e)[:80]}"
    d = OUT / bid
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    ref, inp = d / "reference.kicad_pcb", d / "input.kicad_pcb"
    shutil.copyfile(p, ref)
    for ext in EXTS:
        if p.with_suffix(ext).exists():
            shutil.copyfile(p.with_suffix(ext), ref.with_suffix(ext))
            shutil.copyfile(p.with_suffix(ext), inp.with_suffix(ext))
    strip_board(ref, inp)
    st = build.stats(sexpr.parse_file(inp))
    reasons = []
    if st["copper_layers"] > 4:
        reasons.append(f"{st['copper_layers']} copper layers")
    chk = d / "_check"  # reference minus teardrop zones: the input has none (they count as routing copper)
    chk.mkdir()
    for f in d.glob("reference.*"):
        shutil.copyfile(f, chk / f.name)
    rt = sexpr.parse_file(ref)
    build.strip_teardrops(rt)
    (chk / "reference.kicad_pcb").write_text(sexpr.dump(rt) + "\n")
    ref_chk = chk / "reference.kicad_pcb"
    integ = integrity.compare(inp, ref_chk)
    if not integ["ok"]:
        reasons.append("integrity: " + json.dumps(integ["diffs"][:1])[:120])
    t = metrics.tiers(inp, ref_chk)
    if not t["clean_pass"]:
        reasons.append(f"reference not clean_pass (T1={t['T1_shorts']} T2={t['T2_legal_completion']} "
                       f"T3={t['T3_drc_errors']} flags={t['flags']})"[:200])
    shutil.rmtree(chk)
    if reasons:
        shutil.rmtree(d)
        return None, "; ".join(reasons)
    gen = sexpr.find(ref_tree, "generator_version")
    row = {"id": bid, "source_url": p.as_uri(), "license": license_of(p),
           "kicad_version": str(sexpr.atom(gen)) if gen else f"file_format:{sexpr.atom(sexpr.find(ref_tree, 'version'))}",
           "sha256_input": build.sha256(inp), "sha256_reference": build.sha256(ref),
           "copper_layers": st["copper_layers"], "routable_nets": st["nets"], "pads": st["pads"],
           "level": level_of(st), "family": p.parent.name if p.parent != DEMOS else bid}
    return row, None


def main(demos: Path = DEMOS) -> dict:
    rows, skipped = [], []
    for p in sorted(demos.glob("*/*.kicad_pcb")):
        row, why = process(p)
        if row:
            rows.append(row)
        else:
            skipped.append({"id": slug(p), "reason": why})
    (ROOT / "data").mkdir(exist_ok=True)
    mp = ROOT / "data" / "manifest.jsonl"
    keep = [json.loads(ln) for ln in mp.read_text().splitlines() if '"synth-planted-v0"' in ln] if mp.exists() else []
    # generated rows come from scripts/synth/planted.py and are preserved
    mp.write_text("".join(json.dumps(r) + "\n" for r in rows + keep))
    (ROOT / "data" / "manifests").mkdir(exist_ok=True)
    small = [r["id"] for r in rows if r["routable_nets"] <= 10]
    cand = {"name": "smoke-candidates-v0", "ids": [r["id"] for r in rows], "n_small_le10_nets": len(small),
            "small_ids": small, "skipped": skipped,
            "note": "demo boards only (GitHub unreachable from sandbox); generated boards come from pcb-0b8"}
    (ROOT / "data" / "manifests" / "smoke-candidates-v0.json").write_text(json.dumps(cand, indent=1) + "\n")
    lv: dict[str, int] = {}
    for r in rows:
        lv[r["level"]] = lv.get(r["level"], 0) + 1
    return {"boards": len(rows), "skipped": len(skipped), "small": len(small), "levels": lv}


if __name__ == "__main__":
    print(json.dumps(main()))
