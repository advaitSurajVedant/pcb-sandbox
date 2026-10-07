"""KiCad DRC through tools/kicad-cli, summarized as violation counts (T1 shorts, T2 unconnected, T3 errors).

run(board) copies the board (and its same-stem .kicad_pro/.kicad_dru) into a temp dir, runs
    tools/kicad-cli pcb drc --format json --severity-all --severity-exclusions --units mm
and returns a summary dict (see README.md). The input directory is never written to.

Pass rules_from=<input board> to judge a routed board under the *input's* project rules: then only the
rules_from project files are used and anything the routed board ships next to it is ignored.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import tempfile
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KICAD_CLI = ROOT / "tools" / "kicad-cli"
FLAGS = ["--format", "json", "--severity-all", "--severity-exclusions", "--units", "mm"]
SHORT_TYPE = "shorting_items"
PROJECT_EXTS = (".kicad_pro", ".kicad_dru")


class DRCError(RuntimeError):
    """kicad-cli failed or produced no report; never treat this as a clean board."""


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _project_files(board: Path, rules_from: Path | None) -> dict[str, Path]:
    """Map extension -> existing project file that should accompany the board."""
    src = Path(rules_from) if rules_from is not None else board
    if src.is_dir():
        pcbs = sorted(src.glob("*.kicad_pcb"))
        if len(pcbs) != 1:
            raise DRCError(f"rules_from directory {src} must hold exactly one .kicad_pcb")
        src = pcbs[0]
    out = {}
    for ext in PROJECT_EXTS:
        p = src.with_suffix(ext)
        if p.is_file():
            out[ext] = p
    return out


def _is_excluded(item: dict) -> bool:
    return item.get("severity") == "exclusion" or bool(item.get("excluded"))


def summarize(report: dict) -> dict:
    """Turn a kicad-cli DRC JSON report into counts. Excluded items are counted separately, never dropped."""
    violations = report.get("violations") or []
    unconnected = report.get("unconnected_items") or []
    parity = report.get("schematic_parity") or []
    by_type: dict[str, Counter] = defaultdict(Counter)
    errors = warnings = excluded = shorts = 0
    for v in violations:
        t = v.get("type", "?")
        if _is_excluded(v):
            excluded += 1
            by_type[t]["excluded"] += 1
            continue
        sev = v.get("severity", "?")
        by_type[t][sev] += 1
        if sev == "error":
            errors += 1
        elif sev == "warning":
            warnings += 1
        if t == SHORT_TYPE:
            shorts += 1
    for u in unconnected:
        t = u.get("type", "unconnected_items")
        key = "excluded" if _is_excluded(u) else u.get("severity", "?")
        by_type[t][key] += 1
        if key == "excluded":
            excluded += 1
    return {
        "kicad_version": report.get("kicad_version"),
        "errors": errors,
        "warnings": warnings,
        "shorts": shorts,
        "unconnected": len(unconnected),
        "excluded": excluded,
        "schematic_parity": len(parity) if isinstance(parity, list) else parity,
        "by_type": {t: dict(c) for t, c in sorted(by_type.items())},
    }


def _ignored_rules(pro: Path | None) -> list[str]:
    """Rule types the project sets to 'ignore' (KiCad then does not report them at all)."""
    if pro is None:
        return []
    try:
        sev = json.loads(pro.read_text())["board"]["design_settings"].get("rule_severities", {})
    except (ValueError, KeyError, TypeError):
        return []
    return sorted(k for k, v in sev.items() if v == "ignore")


def run(board, rules_from=None, timeout: float = 300.0, keep_json=None) -> dict:
    """Run KiCad DRC on `board` and return the summary dict.

    rules_from: board path or directory whose .kicad_pro/.kicad_dru define the rules (default: board's own).
    keep_json: optional path to save the raw kicad-cli JSON report.
    """
    board = Path(board).resolve()
    if not board.is_file():
        raise DRCError(f"board not found: {board}")
    proj = _project_files(board, Path(rules_from).resolve() if rules_from is not None else None)
    with tempfile.TemporaryDirectory(prefix="evaldrc-") as td:
        tdp = Path(td)
        work = tdp / "board.kicad_pcb"
        shutil.copyfile(board, work)
        for ext, p in proj.items():
            shutil.copyfile(p, work.with_suffix(ext))
        out = tdp / "drc.json"
        cmd = [str(KICAD_CLI), "pcb", "drc", *FLAGS, "-o", str(out), str(work)]
        t0 = time.monotonic()
        try:
            cp = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=td)
        except subprocess.TimeoutExpired as e:
            raise DRCError(f"kicad-cli drc timed out after {timeout}s on {board}") from e
        runtime = time.monotonic() - t0
        if cp.returncode != 0 or not out.is_file():
            tail = (cp.stdout + cp.stderr)[-600:]
            raise DRCError(f"kicad-cli drc failed (exit {cp.returncode}) on {board}: {tail}")
        raw = out.read_text()
        if keep_json is not None:
            Path(keep_json).write_text(raw)
    try:
        report = json.loads(raw)
    except ValueError as e:
        raise DRCError(f"kicad-cli drc wrote invalid JSON for {board}") from e
    if "violations" not in report or "unconnected_items" not in report:
        raise DRCError(f"DRC report for {board} lacks violations/unconnected_items")
    res = summarize(report)
    res.update({
        "board": str(board),
        "board_sha256": _sha256(board),
        "rules_files": {ext: {"path": str(p), "sha256": _sha256(p)} for ext, p in proj.items()},
        "ignored_rules": _ignored_rules(proj.get(".kicad_pro")),
        "flags": FLAGS,
        "runtime_s": round(runtime, 3),
    })
    return res


if __name__ == "__main__":  # python3 -m eval.drc <board> [rules_from]
    import sys

    r = run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    print(json.dumps({k: r[k] for k in ("kicad_version", "errors", "warnings", "shorts", "unconnected",
                                        "excluded", "ignored_rules", "runtime_s")}))
