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

import argparse
import hashlib
import json
import re
import shutil
import subprocess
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


SPDX_PATTERNS = [  # (regex on license text, spdx id); first match wins
    (r"GNU AFFERO GENERAL PUBLIC LICENSE", "AGPL-3.0"), (r"GNU LESSER GENERAL PUBLIC LICENSE", "LGPL"),
    (r"GNU GENERAL PUBLIC LICENSE\s+Version 3", "GPL-3.0"), (r"GNU GENERAL PUBLIC LICENSE\s+Version 2", "GPL-2.0"),
    (r"CERN Open Hardware (Licence|License) Version 2 - Strongly", "CERN-OHL-S-2.0"),
    (r"CERN Open Hardware (Licence|License) Version 2 - Weakly", "CERN-OHL-W-2.0"),
    (r"CERN Open Hardware (Licence|License) Version 2 - Permissive", "CERN-OHL-P-2.0"),
    (r"CERN Open Hardware", "CERN-OHL"), (r"Apache License\s+Version 2", "Apache-2.0"),
    (r"Attribution-ShareAlike 4\.0", "CC-BY-SA-4.0"), (r"Attribution 4\.0", "CC-BY-4.0"),
    (r"Permission is hereby granted, free of charge", "MIT"),
    (r"Redistribution and use in source and binary forms", "BSD"), (r"Mozilla Public License", "MPL-2.0"),
]


def repo_license(repo: Path) -> str | None:
    for f in sorted(repo.iterdir()):
        if f.is_file() and re.match(r"(licen[sc]e|copying)", f.name, re.I):
            txt = f.read_text(errors="replace")[:20000]
            for rx, spdx in SPDX_PATTERNS:
                if re.search(rx, txt, re.I):
                    return spdx
    return None


def git_head(repo: Path) -> str:
    return subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


def upgrade(p: Path, dst: Path, refill: bool = False) -> Path | None:
    """Save an older-format board as KiCad 9 (eval.kicad_py resave/refill); None on failure."""
    from eval import kicad_py
    dst.parent.mkdir(parents=True, exist_ok=True)
    try:
        r = kicad_py.run("refill" if refill else "resave", str(p), str(dst), timeout=120)
    except Exception:
        return None
    return dst if r.get("ok") and dst.exists() else None


def pick_rules(orig: Path, upgraded: Path | None, ext: str) -> tuple[Path | None, str]:
    """Project-rules file for one ext: (1) next to the original, (2) written by the upgrade, (3) none."""
    if orig.with_suffix(ext).exists():
        return orig.with_suffix(ext), "orig"
    if upgraded is not None and upgraded.with_suffix(ext).exists():
        return upgraded.with_suffix(ext), "upgraded"
    return None, "none"


def process(p: Path, bid: str | None = None, meta: dict | None = None) -> tuple[dict | None, str | None]:
    bid = bid or slug(p)
    if bid in DUPLICATES:
        return None, "duplicate: " + DUPLICATES[bid]
    if p.stat().st_size > MAX_BYTES:
        return None, f"too large ({p.stat().st_size // 10**6} MB): stress suite"
    upgraded = None
    process.last_rules = {}
    try:
        ref_tree = sexpr.parse_file(p)
        if meta and (meta.get("refill") or not sexpr.find(ref_tree, "generator_version")):
            raise ValueError("resave requested" if meta.get("refill") else "pre-KiCad-8 format")
    except Exception as e:
        if not meta:
            return None, f"unparseable: {str(e)[:80]}"
        up = upgrade(p, ROOT / "runs" / "tmp" / "_upgraded" / (bid + ".kicad_pcb"), bool(meta.get("refill")))
        if not up:
            return None, f"unparseable and kicad-cli upgrade failed: {str(e)[:60]}"
        try:
            ref_tree = sexpr.parse_file(up)
        except Exception as e2:
            return None, f"unparseable after upgrade: {str(e2)[:80]}"
        p = up
        upgraded = up
    d = OUT / bid
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    ref, inp = d / "reference.kicad_pcb", d / "input.kicad_pcb"
    shutil.copyfile(p, ref)
    for ext in EXTS:
        src, how = pick_rules((meta or {}).get("orig", p), upgraded, ext)
        process.last_rules[ext] = how
        if src:
            shutil.copyfile(src, ref.with_suffix(ext))
            shutil.copyfile(src, inp.with_suffix(ext))
    strip_board(ref, inp)
    st = build.stats(sexpr.parse_file(inp))
    reasons = []
    if st["nets"] < 2:
        reasons.append(f"routable_nets {st['nets']} < 2")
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
    process.last_tiers = t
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
    row["rules_source"] = process.last_rules.get(".kicad_pro", "none")
    row["rules_source_dru"] = process.last_rules.get(".kicad_dru", "none")
    if meta:
        row.update(source_url=meta["source_url"], license=meta["license"], family=meta["family"])
    return row, None


def _t3_only(t: dict) -> bool:
    return bool(t) and t.get("T0_integrity_ok", True) and t["T1_shorts"] == 0 and t["T2_legal_completion"] >= 1 \
        and t["T3_drc_errors"] > 0


def do_repo(repo: Path, per_repo: int = 3, tries: int = 8) -> dict:
    """One clone: append passing rows to data/manifest.jsonl and the t3only/skipped lists. Returns a summary."""
    mp = ROOT / "data" / "manifest.jsonl"
    md = ROOT / "data" / "manifests"
    md.mkdir(exist_ok=True)
    owner, name = repo.name.split("__", 1)
    fam = f"github:{owner}/{name}"
    rows = [json.loads(ln) for ln in mp.read_text().splitlines()] if mp.exists() else []
    seen = {r["sha256_reference"] for r in rows}
    out_rows, skipped, t3only = [], [], []
    lic = repo_license(repo)
    pcbs = sorted(repo.rglob("*.kicad_pcb"), key=lambda q: q.stat().st_size)
    if not pcbs:
        return {"repo": fam, "got": 0, "why": "no pcb"}
    if not lic:
        skipped.append({"id": fam, "reason": "no open license file recognised"})
        pcbs = []
    meta = {"license": lic, "family": fam, "source_url": f"https://github.com/{owner}/{name}@{git_head(repo)}"}
    got = n = 0
    for p in pcbs:
        if got >= per_repo or n >= tries:
            break
        rel = str(p.relative_to(repo))
        if p.stat().st_size < 20_000:
            skipped.append({"id": f"{fam}:{rel}", "reason": "under 20 KB (trivial)"})
            continue
        n += 1
        short = hashlib.sha1(rel.encode()).hexdigest()[:6]
        bid = f"{owner}__{name}__{slug(p)}"[:70] + "__" + short
        process.last_tiers = None
        row, why_after = process(p, bid, dict(meta, orig=p, refill=True))
        tiers_after = process.last_tiers
        rules_after = dict(process.last_rules)
        why_before = None
        if not row:  # record the unrefilled verdict too; accept the board if only that one passes
            process.last_tiers = None
            row, why_before = process(p, bid, dict(meta, orig=p))
            if row:
                why_before = None
        if row and row["sha256_reference"] in seen:
            shutil.rmtree(OUT / bid, ignore_errors=True)
            row, why_after = None, "duplicate sha256"
        if row:
            out_rows.append(row)
            seen.add(row["sha256_reference"])
            got += 1
        else:
            rec = {"id": f"{fam}:{rel}", "reason_before_refill": why_before, "reason_after_refill": why_after,
                   "rules_source": rules_after.get(".kicad_pro", "none")}
            skipped.append(rec)
            if why_after and why_after.startswith("reference not clean_pass") and _t3_only(tiers_after):
                t3only.append({"id": bid, "source": rec["id"], "T3_drc_errors": tiers_after["T3_drc_errors"],
                               "drc_types": (tiers_after.get("detail") or {}).get("error_types")})
    if out_rows:
        with mp.open("a") as f:
            f.writelines(json.dumps(r) + "\n" for r in out_rows)
    for fn, items in (("github-v0-skipped.json", skipped), ("github-v0-t3only.json", t3only)):
        q = md / fn
        old = json.loads(q.read_text()) if q.exists() else []
        q.write_text(json.dumps(old + items, indent=1) + "\n")
    return {"repo": fam, "license": lic, "got": got, "ids": [r["id"] for r in out_rows],
            "levels": [r["level"] for r in out_rows], "skipped": len(skipped), "t3only": len(t3only)}


def finalize() -> dict:
    """Write data/manifests/github-v0.json from the github rows in data/manifest.jsonl."""
    rows = [r for r in map(json.loads, (ROOT / "data" / "manifest.jsonl").read_text().splitlines())
            if r["family"].startswith("github:")]
    repos: dict = {}
    lv: dict[str, int] = {}
    for r in rows:
        repos.setdefault(r["family"], {"license": r["license"], "boards": 0})["boards"] += 1
        lv[r["level"]] = lv.get(r["level"], 0) + 1
    (ROOT / "data" / "manifests" / "github-v0.json").write_text(
        json.dumps({"name": "github-v0", "ids": [r["id"] for r in rows], "repos": repos, "levels": lv}, indent=1) + "\n")
    return {"boards": len(rows), "repos": len(repos), "levels": lv}


def main_github(src: Path, names: list[str], progress: Path) -> dict:
    """Process the named clones (src/<owner>__<repo>) not yet in the progress file; append a line per repo."""
    done = {json.loads(ln)["repo"] for ln in progress.read_text().splitlines()} if progress.exists() else set()
    for nm in names:
        repo = src / nm
        o, r = nm.split("__", 1)
        if f"github:{o}/{r}" in done or not repo.is_dir():
            continue
        try:
            res = do_repo(repo)
        except Exception as e:  # keep going; a crash on one repo must not lose the others
            res = {"repo": f"github:{o}/{r}", "got": 0, "error": str(e)[:200]}
        with progress.open("a") as f:
            f.write(json.dumps(res) + "\n")
    return finalize()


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
    keep = [r for r in map(json.loads, mp.read_text().splitlines()) if r["source_url"].startswith("file://") is False] if mp.exists() else []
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
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, help="dir of shallow git clones named <owner>__<repo> (GitHub mode)")
    ap.add_argument("--repos", help="comma-separated clone dir names to process now (resumable via --progress)")
    ap.add_argument("--progress", type=Path, default=ROOT / "runs" / "tmp" / "vlw-progress.jsonl")
    a = ap.parse_args()
    print(json.dumps(main_github(a.source.resolve(), a.repos.split(","), a.progress) if a.source else main()))
