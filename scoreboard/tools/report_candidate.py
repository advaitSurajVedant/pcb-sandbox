"""Assemble the PROTOCOL §8 report for one candidate run on one suite (PROTOCOL §6 decision vs the champion).

Only eval.compare.decide/aggregate and eval.baselines.publish.status/release_commit are called; nothing is rerun.
eval is imported from --eval-root (the release worktree for countable runs), every write goes to absolute paths
in the main tree that holds this script, so the shell cwd does not matter.

Usage (from the main tree):
  uv run python scoreboard/tools/report_candidate.py --spec router/candidates/fr-keepout.json --suite smoke \
      --eval-root runs/wt/e1 --router-commit b0a0669 [--notes notes.json|notes.md] [--run <summary.json>] \
      [--champion null-router] [--reference freerouting-2.4.1] [--out-dir scoreboard/reports] [--check old.json]
Defaults: run = runs/eval/<id>/<suite>/summary.json; champion and reference from scoreboard/champions.json for the
run's suite_version; output stem <finished date>-<suite_version>-<id>. Writes <stem>.json and <stem>.md.
Champion rows come from champions.json champion_run when set (sha256 must equal champion_results summary_sha256;
rebuilt from champion_results when missing), else runs/eval/<champion>/<suite>/summary.json. A champion id equal
to the candidate id is refused (pcb-urr). Prints one JSON summary line.
"""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

MAIN = Path(__file__).resolve().parents[2]


def load(p):
    return json.loads(Path(p).read_text())


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def git(root, *args):
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def rel(p):
    p = Path(p).resolve()
    return str(p.relative_to(MAIN)) if p.is_relative_to(MAIN) else str(p)


def main_path(p):
    p = Path(p)
    return p if p.is_absolute() else MAIN / p


def read_notes(p):
    if p is None:
        return []
    p = main_path(p)
    if p.suffix == ".json":  # a list of notes, or an earlier report (its "notes")
        d = load(p)
        return list(d["notes"] if isinstance(d, dict) else d)
    # text: one note per paragraph (blank-line separated), lines joined with spaces, leading "- " dropped
    paras = [" ".join(ln.strip() for ln in block.splitlines()) for block in p.read_text().split("\n\n")]
    return [s[2:] if s.startswith("- ") else s for s in (x.strip() for x in paras) if s]


def f2(x):
    return "-" if x is None else (f"{x:.3f}" if isinstance(x, float) else str(x))


def rebuild_summary_text(pub):
    """eval/baselines/publish.py inverse: the summary.json text a published baseline was made from.
    Row key order follows eval/run_suite.run_one (tiers.detail last). Callers check the sha256."""
    rows = []
    for b in pub["boards"]:
        r = {k: b[k] for k in ("board", "seed", "status", "runtime_s", "input_sha256", "routed_sha256")}
        r["candidate_info"] = b.get("candidate_info")
        r["tiers"] = dict(b["tiers"]) | {"detail": b.get("detail", {})}
        rows.append(r)
    return json.dumps({"meta": pub["meta"], "rows": rows, "aggregate": pub["aggregate"]}, indent=1)


def baseline_rows(bid, role, cs, sv, suite):
    """Rows of a champion or reference baseline plus the check record for the report (pcb-urr).
    role: "champion" or "reference_baseline". When champions.json pins a run for this id (champion_run /
    reference_run), that file is used; it is rebuilt from the published results if missing, and a sha256 that
    differs from the published summary_sha256 stops the report. Otherwise runs/eval/<id>/<suite>/summary.json."""
    key = "champion_results" if role == "champion" else "reference_results"
    run_key = "champion_run" if role == "champion" else "reference_run"
    configured = bid == cs.get(role)
    pub = main_path((cs.get(key) if configured else None) or f"scoreboard/baselines/{bid}-{sv}.json")
    pinned = cs.get(run_key) if configured else None
    sp = main_path(pinned) if pinned else MAIN / "runs/eval" / bid / suite / "summary.json"
    p = load(pub) if pub.exists() else {}
    rebuilt = False
    if pinned:
        if not p.get("summary_sha256"):
            raise SystemExit(f"{run_key} {pinned} is pinned for {bid}, but {rel(pub)} is missing or has no "
                             f"summary_sha256")
        if not sp.exists():
            text = rebuild_summary_text(p)
            if hashlib.sha256(text.encode()).hexdigest() != p["summary_sha256"]:
                raise SystemExit(f"{rel(sp)} is missing and a rebuild from {rel(pub)} does not reproduce its "
                                 f"summary_sha256")
            sp.parent.mkdir(parents=True, exist_ok=True)
            sp.write_text(text)
            rebuilt = True
        if sha(sp) != p["summary_sha256"]:
            raise SystemExit(f"{rel(sp)} ({run_key} of {bid}) has sha256 {sha(sp)[:12]}, but {rel(pub)} has "
                             f"summary_sha256 {p['summary_sha256'][:12]}: the champion rows were overwritten. Move "
                             f"the file aside; the next report rebuilds it from the published results")
    check = {"published": rel(pub), "sha256": sha(pub) if pub.exists() else None, "status": p.get("status"),
             "rows_equal": sp.exists() and p.get("summary_sha256") == sha(sp), "run": rel(sp)}
    if rebuilt:
        check["rebuilt_from_published"] = True
    return load(sp), check


def main(argv=None):
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("--spec", required=True, help="candidate spec path (router/candidates/<id>.json)")
    ap.add_argument("--suite", required=True, help="suite name as given to eval.run_suite (smoke, dev)")
    ap.add_argument("--candidate", help="candidate id (default: the spec's id)")
    ap.add_argument("--eval-root", default=str(MAIN), help="tree whose eval/ is imported (release worktree)")
    ap.add_argument("--run", help="candidate summary.json (default runs/eval/<id>/<suite>/summary.json)")
    ap.add_argument("--champion", help="champion id (default: champions.json for the suite version)")
    ap.add_argument("--reference", help="reference baseline id (default: champions.json)")
    ap.add_argument("--router-commit", help="router/ commit the run used (default: last main commit on router/)")
    ap.add_argument("--notes", help="analysis notes: .json list or earlier report, or text, one note per paragraph")
    ap.add_argument("--out-dir", default="scoreboard/reports")
    ap.add_argument("--stem", help="output file stem (default <finished date>-<suite_version>-<id>)")
    ap.add_argument("--check", help="existing report json to compare the new json with")
    a = ap.parse_args(argv)

    root = main_path(a.eval_root).resolve()
    sys.path.insert(0, str(root))
    import eval  # noqa: E402
    from eval import compare  # noqa: E402
    from eval.baselines import publish  # noqa: E402
    eval_file = Path(eval.__file__).resolve()
    if not eval_file.is_relative_to(root):
        raise SystemExit(f"eval imported from {eval_file}, not from --eval-root {root}")

    spec_path = main_path(a.spec)
    spec = load(spec_path)
    cid = a.candidate or spec["id"]
    a_p = main_path(a.run) if a.run else MAIN / "runs/eval" / cid / a.suite / "summary.json"
    A = load(a_p)
    meta = A["meta"]
    warnings = []
    if meta.get("candidate") != cid:
        warnings.append(f"run candidate {meta.get('candidate')} != {cid}")
    if meta.get("spec") != spec:
        warnings.append("spec file differs from the spec recorded in the run meta (report uses the run meta)")
    sv = meta.get("suite_version") or a.suite

    champs = load(MAIN / "scoreboard/champions.json")
    cs = champs.get("suites", {}).get(sv, {})
    champ = a.champion or cs.get("champion") or champs["default"]["champion"]
    refid = a.reference or cs.get("reference_baseline") or champs["default"]["reference_baseline"]
    if champ == cid:
        raise SystemExit(f"champion id {champ} == candidate id {cid}: the report would compare the run with "
                         f"itself. A promoted router is recorded as <id>@v<N> with champion_run in champions.json; "
                         f"pass --champion <other id> to compare with another baseline")

    B, b_check = baseline_rows(champ, "champion", cs, sv, a.suite)
    R, r_check = baseline_rows(refid, "reference_baseline", cs, sv, a.suite)
    if (MAIN / b_check["run"]).resolve() == a_p.resolve():
        raise SystemExit(f"candidate run {rel(a_p)} is the champion run {b_check['run']}")

    status = publish.status(meta, root)
    cmp_champ = compare.decide(A["rows"], B["rows"], meta, B["meta"], meta.get("suite_role", a.suite))
    cmp_ref = compare.decide(A["rows"], R["rows"], meta, R["meta"], meta.get("suite_role", a.suite))
    agg = compare.aggregate(A["rows"])

    router_commit = a.router_commit or git(MAIN, "log", "-1", "--format=%h", "--", "router")
    if root == MAIN.resolve():
        run_tree = (f"main tree at {git(MAIN, 'rev-parse', '--short=7', 'HEAD')}; eval imported from "
                    f"{str(eval_file).replace(str(root), '<main>')}")
        run_dir = f"runs/eval/{cid}/{a.suite}"
    else:
        wt = git(root, "rev-parse", "--short=7", "HEAD")
        rc = publish.release_commit(meta.get("evaluator", ""), root)
        extra = (git(root, "diff", "--name-only", rc, "HEAD", "--", "eval/") or "").split() if rc else []
        rel_txt = f"release {rc[:7]}" + (" + " + ", ".join(extra) if extra else "") if rc else "no release"
        run_tree = (f"detached worktree at {wt} ({rel_txt}); router/ restored from master ({router_commit}); "
                    f"eval imported from {str(eval_file).replace(str(root), '<worktree>')}")
        run_dir = (f"runs/eval/{cid}/{a.suite} (copied from the worktree; row paths name the removed worktree "
                   f"{rel(root)})")

    multi = len({r.get("seed") for r in A["rows"]}) > 1
    ref_rows = {}
    for r in R["rows"]:
        ref_rows.setdefault((r["board"], r.get("seed")), r)
        ref_rows.setdefault((r["board"], None), r)
    per_ref = {p["board"]: p for p in cmp_ref["per_board"]}
    boards, deltas, table = [], {}, []
    table.append(f"| board | req | T1 | T2 | T3 | vias | s | keepouts | deleted | exit | flags | vs {refid} |")
    table.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in A["rows"]:
        t = r.get("tiers") or {}
        ci = r.get("candidate_info") or {}
        rr = ref_rows.get((r["board"], r.get("seed"))) or ref_rows.get((r["board"], None)) or {}
        rt = rr.get("tiers") or {}
        rci = rr.get("candidate_info") or {}
        leg = ci.get("legalize")
        deleted = leg.get("deleted") if isinstance(leg, dict) else leg
        boards.append({k: r.get(k) for k in ("board", "seed", "status", "runtime_s", "input_sha256", "routed_sha256")}
                      | {"tiers": {k: v for k, v in t.items() if k not in ("detail",)},
                         "detail": t.get("detail"), "candidate_info": ci, "error": r.get("error")})
        req = (t.get("detail") or {}).get("required")
        fr_tl = rci.get("freerouting_s") is not None and rci["freerouting_s"] >= rci.get("job_timeout_s", 1e9) - 1
        a_tl = ci.get("freerouting_exit") == "killed" or (r.get("runtime_s") or 0) >= ci.get("job_timeout_s", 1e9)
        vs = per_ref.get(r["board"], {"result": "-", "tier": None})
        deltas[f"{r['board']}/s{r.get('seed')}" if multi else r["board"]] = {
            "T1": [t.get("T1_shorts"), rt.get("T1_shorts")],
            "T2": [t.get("T2_legal_completion"), rt.get("T2_legal_completion")],
            "T3": [t.get("T3_drc_errors"), rt.get("T3_drc_errors")], "vias": [t.get("T5_vias"), rt.get("T5_vias")],
            "clean": [t.get("clean_pass"), rt.get("clean_pass")], "runtime_s": [r.get("runtime_s"), rr.get("runtime_s")],
            "time_limited": [a_tl, fr_tl], "legalize_deleted": deleted, "keepouts": ci.get("keepouts"),
            "vs_fr": [vs["result"], vs["tier"]], "status": r.get("status"),
            "capped_types": (t.get("detail") or {}).get("capped_types")}
        table.append(" | ".join([
            f"| {r['board']}" + (f" s{r.get('seed')}" if multi else ""), f2(req),
            f"{f2(t.get('T1_shorts'))} ({f2(rt.get('T1_shorts'))})",
            f"{f2(t.get('T2_legal_completion'))} ({f2(rt.get('T2_legal_completion'))})",
            f"{f2(t.get('T3_drc_errors'))} ({f2(rt.get('T3_drc_errors'))})",
            f"{f2(t.get('T5_vias'))} ({f2(rt.get('T5_vias'))})",
            f"{f2(round(r.get('runtime_s') or 0))} ({f2(round(rr.get('runtime_s') or 0))})",
            f2(ci.get("keepouts")), f2(deleted), str(ci.get("freerouting_exit")),
            " ".join(t.get("flags") or []) or "-",
            f"{vs['result']} {vs['tier'] or ''}".strip() + " |"]))

    # published copy: the unversioned best-run file, else a versioned <id>-v<N>-<sv>.json (pcb-r6i baseline rule)
    a_sha = sha(a_p)
    pub_dir = MAIN / "scoreboard/baselines"
    pub_file = pub_dir / f"{cid}-{sv}.json"
    for p in [pub_file] + sorted(pub_dir.glob(f"{cid}-v*-{sv}.json")):
        if p.exists() and load(p).get("summary_sha256") == a_sha:
            pub_file = p
            break
    else:
        warnings.append(f"{rel(pub_file)} missing or not published from this summary (run eval.baselines.publish)")
    report = {
        "id": cid, "evaluator": meta.get("evaluator"), "status": status,
        "eval_commit": meta.get("eval_commit"), "router_commit": router_commit, "run_tree": run_tree,
        "kicad_version": meta.get("kicad_version"), "suite": meta.get("suite"),
        "suite_version": meta.get("suite_version"), "suite_sha256": meta.get("suite_sha256"),
        "canary_gate": meta.get("canary_gate"), "budget": meta.get("budget"), "hardware": meta.get("hardware"),
        "seeds": meta.get("seeds"), "started": meta.get("started"), "finished": meta.get("finished"),
        "spec": meta.get("spec"), "boards": boards, "aggregate": agg,
        "champion": {"id": champ, "results": b_check},
        "comparison": cmp_champ,
        "reference": {"id": refid, "results": r_check,
                      "comparison": cmp_ref, "aggregate": compare.aggregate(R["rows"]), "deltas": deltas},
        "published": {"file": rel(pub_file), "summary_sha256": a_sha, "run_dir": run_dir},
        "decision": cmp_champ["decision"], "reason": cmp_champ["reason"],
        "notes": read_notes(a.notes),
    }
    out_dir = main_path(a.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = a.stem or f"{(meta.get('finished') or '')[:10]}-{sv}-{cid}"
    out_json = out_dir / f"{stem}.json"
    out_json.write_text(json.dumps(report, indent=1) + "\n")

    gate = meta.get("canary_gate") or {}
    bud = meta.get("budget") or {}
    ragg = report["reference"]["aggregate"]

    def wlt(c):
        return f"{c['wins']} wins, {c['losses']} losses, {c['ties']} ties"

    md = [f"# Report: {cid} on {sv} under evaluator {meta.get('evaluator')} ({(meta.get('finished') or '')[:10]})",
          "", "Generated by scoreboard/tools/report_candidate.py from the run summaries; numbers come from "
          "eval.compare (PROTOCOL §6) only.", "",
          f"Decision against the champion {champ}: **{cmp_champ['decision']}** ({cmp_champ['reason']}); "
          f"{wlt(cmp_champ)}.",
          f"Against the reference {refid}: **{cmp_ref['decision']}** ({cmp_ref['reason']}); {wlt(cmp_ref)}.", "",
          "| | |", "|---|---|",
          f"| status | **{status}** |",
          f"| results | {rel(pub_file)} (summary sha256 {a_sha[:8]}...) and report {rel(out_json)} |",
          f"| run tree | {run_tree} |",
          f"| run | {meta.get('started')} to {meta.get('finished')}; spec {rel(spec_path)}, seeds {meta.get('seeds')} |",
          f"| canary gate | {gate.get('flagged')}/{gate.get('total')} flagged, "
          f"{len(gate.get('false_positives') or [])} false positives |",
          f"| conditions | {sv} (sha256 {str(meta.get('suite_sha256'))[:8]}...), {agg.get('n')} rows, "
          f"{bud.get('wall_s_per_board')} s/board, KiCad {meta.get('kicad_version')}, {meta.get('hardware')} |",
          f"| champion results | {b_check['published']} (status {b_check['status']}, rows equal {b_check['rows_equal']}) |",
          f"| reference results | {r_check['published']} (status {r_check['status']}, rows equal "
          f"{r_check['rows_equal']}) |", "",
          "## Aggregate", "", f"| | {cid} | {refid} |", "|---|---|---|"]
    md += [f"| {k} | {f2(agg.get(k))} | {f2(ragg.get(k))} |" for k in agg]
    md += ["", f"## Per board ({cid}, {refid} in parentheses)", "",
           "keepouts and deleted come from candidate_info (legalize pass); exit = freerouting_exit.", ""] + table
    if report["notes"]:
        md += ["", "## Notes", ""] + [f"- {n}" for n in report["notes"]]
    if warnings:
        md += ["", "## Warnings", ""] + [f"- {w}" for w in warnings]
    out_md = out_dir / f"{stem}.md"
    out_md.write_text("\n".join(md) + "\n")

    summary = {"status": status, "decision": cmp_champ["decision"], "reason": cmp_champ["reason"],
               "wlt_champ": [cmp_champ["wins"], cmp_champ["losses"], cmp_champ["ties"]],
               "vs_ref": [cmp_ref["decision"], cmp_ref["wins"], cmp_ref["losses"], cmp_ref["ties"]],
               "rows_equal": [b_check["rows_equal"], r_check["rows_equal"]], "warnings": warnings,
               "out": [rel(out_json), rel(out_md)]}
    if a.check:
        old = load(main_path(a.check))
        summary["check"] = {"identical": main_path(a.check).read_bytes() == out_json.read_bytes(),
                            "differing_keys": sorted(k for k in set(old) | set(report) if old.get(k) != report.get(k))}
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
