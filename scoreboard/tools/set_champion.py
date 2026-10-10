"""Set the champion of one suite in scoreboard/champions.json (replaces the hand edit; pcb-j7g).

Usage (from the main tree), first with --dry-run:
  uv run python scoreboard/tools/set_champion.py --suite-key smoke-v1 --candidate fr-keepout@v16 \
      --router-commit 20c48ec --evaluator e3 --run runs/eval/fr-keepout@v16-e3/smoke/summary.json \
      --results scoreboard/baselines/fr-keepout-v16-e3-smoke-v1.json --decided-by "<report, rule, bead>" \
      [--file scoreboard/champions.json] [--spec-path router/candidates/<id>.json] [--dry-run]

It changes only .suites.<suite-key>: the old champion fields (every key that starts with "champion", plus
decided_by, since and previous_champion) are nested under previous_champion, the new ones are written in their
place and since becomes today. Every other key of the entry, every other suite and the file's top-level keys
stay as they are. It refuses (exit text, nothing written) when:
- the run or the results file is missing (it never rebuilds a run), or their rows differ: the check is
  report_candidate.baseline_rows, the one the reports use (run sha256 == results summary_sha256);
- the results file is not a countable <evaluator> publication of this suite (status, suite_version, suite_sha256),
  or belongs to another candidate id or spec version;
- the spec at --router-commit does not have version N (git show <commit>:<spec path>);
- the entry already names this champion with this run, results and evaluator.
Prints one JSON line: old, new, rows_equal, written, review (kept keys that may still describe the old champion:
edit those by hand), warnings. A 3-run bar (champion_runs, champion_bar; playbook publish-noise-floor-and-bar) is
not written by this tool: on such an entry it nests those keys with the old champion and lists the rest in review.
"""
import argparse
import datetime
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import report_candidate as rc  # noqa: E402

REPO = Path(__file__).resolve().parents[2]  # git questions go to the tree that holds this script
NESTED = ("decided_by", "since", "previous_champion")


def champion_key(k):
    return k.startswith("champion") or k in NESTED


def spec_version_at(commit, spec_path):
    """Version of the candidate spec at a router commit, None if git cannot show it."""
    text = rc.git(REPO, "show", f"{commit}:{spec_path}")
    try:
        return json.loads(text).get("version") if text else None
    except json.JSONDecodeError:
        return None


def check_results(pub, a, cid, n, entry):
    """Problems that make the published results the wrong file for this champion."""
    meta = pub.get("meta", {})
    problems = []
    if pub.get("status") != a.evaluator:
        problems.append(f"results status is {pub.get('status')!r}, not {a.evaluator!r}")
    if meta.get("suite_version") != a.suite_key:
        problems.append(f"results suite_version is {meta.get('suite_version')!r}, not {a.suite_key!r}")
    if entry.get("suite_sha256") and meta.get("suite_sha256") != entry["suite_sha256"]:
        problems.append("results suite_sha256 differs from the entry's")
    if str(meta.get("candidate", "")).split("@")[0] != cid:
        problems.append(f"results candidate is {meta.get('candidate')!r}, not {cid!r}")
    v = (meta.get("spec") or {}).get("version")
    if v is not None and v != n:
        problems.append(f"results spec version is {v}, not {n}")
    return problems


def new_entry(entry, block, today):
    """The entry with the old champion fields nested under previous_champion and `block` in their place."""
    old = {k: v for k, v in entry.items() if champion_key(k) and k != "previous_champion"}
    if "previous_champion" in entry:
        old["previous_champion"] = entry["previous_champion"]
    block = dict(block)
    if old:
        block["previous_champion"] = old
    out, placed = {}, False
    for k, v in entry.items():
        if k == "since":
            out[k] = today
        elif not champion_key(k):
            out[k] = v
        elif not placed:
            out.update(block)
            placed = True
    if not placed:
        out.update(block)
    out.setdefault("since", today)
    return out


def write_atomic(path, text):
    tmp = path.with_name(f"{path.name}.tmp-{os.getpid()}")
    with open(tmp, "w") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def main(argv=None):
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("--file", help="champions.json path (default scoreboard/champions.json)")
    ap.add_argument("--suite-key", required=True, help="key under .suites, e.g. smoke-v1")
    ap.add_argument("--candidate", required=True, help="<id>@v<N>")
    ap.add_argument("--router-commit", required=True, help="router/ commit of the scored run")
    ap.add_argument("--evaluator", required=True, help="evaluator of the rows, e.g. e5")
    ap.add_argument("--run", required=True, help="the champion's summary.json (runs/eval/...)")
    ap.add_argument("--results", required=True, help="its published rows (scoreboard/baselines/...json)")
    ap.add_argument("--decided-by", required=True, help="report, rule and bead behind the change")
    ap.add_argument("--spec-path", help="candidate spec (default router/candidates/<id>.json)")
    ap.add_argument("--dry-run", action="store_true", help="check and print, write nothing")
    a = ap.parse_args(argv)

    m = re.fullmatch(r"([A-Za-z0-9_.-]+)@v(\d+)", a.candidate)
    if not m:
        raise SystemExit(f"--candidate {a.candidate!r} is not <id>@v<N>")
    cid, n = m.group(1), int(m.group(2))
    spec_path = a.spec_path or f"router/candidates/{cid}.json"
    path = rc.main_path(a.file or "scoreboard/champions.json")
    raw = path.read_text()
    data = json.loads(raw)
    entry = data.get("suites", {}).get(a.suite_key)
    if entry is None:
        raise SystemExit(f"{rc.rel(path)} has no suite {a.suite_key!r} (has: {sorted(data.get('suites', {}))})")

    run, results = rc.main_path(a.run), rc.main_path(a.results)
    missing = [rc.rel(p) for p in (run, results) if not p.is_file()]
    if missing:
        raise SystemExit(f"missing: {', '.join(missing)} (nothing is rebuilt here)")
    problems = check_results(rc.load(results), a, cid, n, entry)
    at = spec_version_at(a.router_commit, spec_path)
    if at != n:
        problems.append(f"{spec_path} at {a.router_commit} has version {at}, not {n}")
    block = {"champion": a.candidate,
             "champion_spec": f"{spec_path} at {a.router_commit} (spec version {n})",
             "champion_router_commit": a.router_commit,
             "champion_results": rc.rel(results),
             "champion_run": rc.rel(run),
             "champion_evaluator": a.evaluator,
             "decided_by": a.decided_by}
    same = ("champion", "champion_results", "champion_run", "champion_evaluator")
    if all(entry.get(k) == block[k] for k in same):
        problems.append(f"{a.suite_key} already names {a.candidate} with this run, results and evaluator")
    if problems:
        raise SystemExit("refused: " + "; ".join(problems))
    try:  # the reports' own check: raises when the run's sha256 is not the published summary_sha256
        _, check = rc.baseline_rows(a.candidate, "champion", block, a.suite_key, entry.get("suite"))
    except SystemExit as e:
        raise SystemExit(f"refused: rows differ: {e}") from None
    if not check["rows_equal"]:
        raise SystemExit(f"refused: rows differ: {check}")

    today = datetime.date.today().isoformat()
    updated = new_entry(entry, block, today)
    old_id = entry.get("champion")
    review = [k for k, v in updated.items()
              if not champion_key(k) and not k.startswith(("suite", "reference"))
              and (k != "note" or (old_id and old_id in json.dumps(v)))]
    warnings = []
    if raw != json.dumps(data, indent=1) + "\n":
        warnings.append("the file was not in json.dumps(indent=1) form: the write reformats all of it")
    data["suites"][a.suite_key] = updated
    if not a.dry_run:
        write_atomic(path, json.dumps(data, indent=1) + "\n")
    print(json.dumps({"file": rc.rel(path), "suite_key": a.suite_key,
                      "old": {k: v for k, v in entry.items()
                              if champion_key(k) and k not in ("decided_by", "previous_champion")},
                      "new": block | {"since": today}, "rows_equal": check["rows_equal"],
                      "written": not a.dry_run, "review": review, "warnings": warnings}))


if __name__ == "__main__":
    main()
