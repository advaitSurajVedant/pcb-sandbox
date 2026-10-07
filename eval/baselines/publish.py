"""Publish a baseline suite run to scoreboard/baselines/<candidate>-<suite_version>.json (PROTOCOL §7).

The status says whether the numbers count: "e1" only if eval/VERSION exists and names the evaluator of the run,
the run's eval commit is clean, its eval/ tree equals the tree of the release commit of that evaluator
(eval/RELEASES; the bookkeeping files VERSION and RELEASES are not compared), and the canary gate ran on the
whole suite; otherwise "informational (<reason>)".
CLI: python3 -m eval.baselines.publish runs/eval/<id>/<suite>/summary.json   prints one JSON line
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from eval.suites import build

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / "scoreboard" / "baselines"
# Not part of the scoring code: VERSION is the human's approval, RELEASES records the release commit.
BOOKKEEPING = ("eval/VERSION", "eval/RELEASES")


def release_commit(evaluator: str, root: Path = ROOT) -> str | None:
    """The release commit of `evaluator` from its line in eval/RELEASES (`<evaluator> <release commit> ...`).
    A commit hash after the name in eval/VERSION is the approved commit, which the release commit may differ
    from by score-neutral changes (the evaluator name, the DRAFT line), so it is not used here."""
    rel = root / "eval" / "RELEASES"
    if rel.exists():
        for ln in rel.read_text().splitlines():
            t = ln.split("#", 1)[0].split()
            if len(t) >= 2 and t[0] == evaluator:
                return t[1]
    return None


def same_eval_tree(a: str, b: str, root: Path = ROOT) -> bool | None:
    """True if commits a and b have the same eval/ tree apart from BOOKKEEPING; None if git cannot tell."""
    for c in (a, b):
        r = subprocess.run(["git", "cat-file", "-e", f"{c}^{{commit}}"], cwd=root, capture_output=True)
        if r.returncode != 0:
            return None
    r = subprocess.run(["git", "diff", "--quiet", a, b, "--", "eval",
                        *[f":(exclude){p}" for p in BOOKKEEPING]], cwd=root, capture_output=True)
    return {0: True, 1: False}.get(r.returncode)


def status(meta: dict, root: Path = ROOT) -> str:
    v = root / "eval" / "VERSION"
    if not v.exists():
        return "informational (no evaluator release: eval/VERSION missing)"
    if not v.read_text().split() or v.read_text().split()[0] != meta.get("evaluator"):
        return "informational (evaluator differs from eval/VERSION)"
    commit = str(meta.get("eval_commit", ""))
    if commit.endswith("+dirty"):
        return "informational (eval/ had uncommitted changes)"
    if not isinstance(meta.get("canary_gate"), dict) or meta.get("subset"):
        return "informational (canary gate skipped or board subset)"
    rel = release_commit(meta["evaluator"], root)
    if rel is None:
        return f"informational (no release commit recorded for {meta['evaluator']} in eval/RELEASES)"
    same = same_eval_tree(rel, commit, root)
    if same is None:
        return f"informational (cannot compare eval/ at {commit[:12] or '?'} with release {rel[:12]})"
    if not same:
        return f"informational (eval/ at {commit[:12]} differs from release {meta['evaluator']} {rel[:12]})"
    return meta["evaluator"]


def publish(summary_path, out_dir=OUT, root: Path = ROOT) -> Path:
    s = json.loads(Path(summary_path).read_text())
    m = s["meta"]
    rows = [{k: r[k] for k in ("board", "seed", "status", "runtime_s", "input_sha256", "routed_sha256")}
            | {"tiers": {k: v for k, v in r["tiers"].items() if k != "detail"},
               "detail": r["tiers"].get("detail", {}), "candidate_info": r.get("candidate_info")}
            for r in s["rows"]]
    rep = {"id": f"{m['candidate']}-{m['suite_version']}", "status": status(m, root),
           "summary_sha256": build.sha256(Path(summary_path)), "meta": m, "aggregate": s["aggregate"], "boards": rows}
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    out = Path(out_dir) / f"{rep['id']}.json"
    out.write_text(json.dumps(rep, indent=1) + "\n")
    return out


if __name__ == "__main__":
    o = publish(sys.argv[1])
    r = json.loads(o.read_text())
    print(json.dumps({"published": str(o.relative_to(ROOT)), "status": r["status"], "aggregate": r["aggregate"]}))
