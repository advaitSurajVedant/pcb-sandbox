"""S8 dev waves of the track-width release (e8): per wave a pre reading, ONE eval/jobs/aa_runs.py job, a post reading.

  uv run python scoreboard/tools/e8_dev_waves.py make CFG             specs + one aa_runs plan per wave + trees.json
  uv run python scoreboard/tools/e8_dev_waves.py check CFG            no route: readings now, aa_runs --dry-run per wave,
                                                                      the w1 manifests at the release, stored hours
  tools/gpu-run <name> uv run python scoreboard/tools/e8_dev_waves.py run CFG --wave K     the job of wave K
  uv run python scoreboard/tools/e8_dev_waves.py gate CFG             rule (c): exit 1 unless every wave that ran has a
                                                                      full, passing post stamped after its rows

CFG (JSON): name, task, evaluator, release_commit, out, cpus, suites, candidates [{tag, router_commit, version}], runs,
load_start_max, loaded_above, wait_s, hours_from {suite: [summary.json paths]}, wall_from {suite: [record, suite]}.
Wave K runs spec r<K> of every candidate on every suite, candidates interleaved per suite and their order flipped on
even waves (A/B, then B/A). Each spec = router/candidates/fr-keepout.json AT the candidate's router commit (its own
command, never the working tree's) with the cpu_wrap prefix (as the e5 to e7 A/A runs had), id fr-keepout@<tag>-e8-r<K>.

Readings (release plan "WAVE READINGS FOR S6 AND S8 TO S10" (a) to (e); scoreboard/reports/2026-10-13-wave-post-
reading-check.md). pre and post call the SAME tree_checks(): every archive tree the job executes by tree id against
the ids `make` wrote (the release commit's eval/, each router commit's router/: tree id equal = blob for blob), the e8
content guard (scoreboard/tools/e8_tree_rule.py) read AT the release commit and on the working files, git status of
eval/ and of the orchestration files (not_as_written; eval/RELEASES exempt as in the guard), HEAD. post adds the rows'
status fields (the aa_runs record and each run's summary.json) and the job's exit code. Every reading is one line of
<out>/readings.jsonl with label, wave, stamp (time.time()) and the parts archive, tree_rule, status.
- a failing pre: no job, exit 1. A failing post: exit 1, the wave is SET ASIDE (its rows unread; move its run folders
  aside, then run the wave again: only the last job of a wave counts).
- LOADED (the place-v2 rule carried over): a wave starts only under 1-min load < load_start_max (waits up to wait_s,
  else exit 1 with no job); a wave whose aa_runs record holds a 1-min load above loaded_above is set aside.
- gate = rule (c): every report generator of these runs calls gate_problems() first and stops on any problem: a wave
  that ran with no post after its last pre, a post lacking archive, tree_rule or status, a post that names a failure,
  a post stamped before its rows files' last write (read from disk at gate time).
Not part of the scored evaluator: it orchestrates eval/jobs/aa_runs.py of the main tree. Prints one JSON line.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard" / "tools"))
import e8_tree_rule as E8  # noqa: E402

AA = "eval/jobs/aa_runs.py"
WRAP = ["python3", "runs/aa-tools/cpu_wrap.py"]
ORCH = ("eval", "scoreboard/tools/e8_dev_waves.py", "scoreboard/tools/check_router_pin.py",
        "scoreboard/tools/e8_tree_rule.py", "scoreboard/tools/e8_tree_content.json")
PARTS = ("archive", "tree_rule", "status")
SLIM = ("ok", "read", "files", "content_files", "n_missing", "n_extra", "n_wrong", "wrong", "releases_has_e8_line",
        "content_sha256")


def git(*a: str) -> tuple[int, str]:
    r = subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True)
    return r.returncode, r.stdout


def one(*a: str) -> str:
    rc, out = git(*a)
    return out.strip() if rc == 0 else ""


def path_of(rel: str) -> Path:
    return Path(rel) if Path(rel).is_absolute() else ROOT / rel


def rel_to_root(p: Path) -> str:
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        return str(p)


def out_dir(cfg: dict) -> Path:
    return path_of(cfg["out"])


def spec_id(tag: str, n: int) -> str:
    return f"fr-keepout@{tag}-e8-r{n}"


def wave_order(cfg: dict, wave: int) -> list[tuple[dict, str]]:
    cands = list(cfg["candidates"])
    if wave % 2 == 0:
        cands.reverse()
    return [(c, s) for s in cfg["suites"] for c in cands]


def write_once(f: Path, text: str) -> None:
    if f.is_file() and f.read_text() != text:
        raise RuntimeError(f"{f} exists with other content (never rewritten)")
    f.parent.mkdir(parents=True, exist_ok=True)
    if not f.is_file():
        f.write_text(text)


def make(cfg: dict) -> dict:
    out, rel = out_dir(cfg), cfg["release_commit"]
    ver = one("show", f"{rel}:eval/VERSION").split()
    if ver[:1] != [cfg["evaluator"]]:
        raise RuntimeError(f"{rel}:eval/VERSION reads {ver}, not {cfg['evaluator']}")
    specs = {}
    for c in cfg["candidates"]:
        base = json.loads(one("show", f"{c['router_commit']}:router/candidates/fr-keepout.json") or "{}")
        if base.get("id") != "fr-keepout" or base.get("version") != c["version"]:
            raise RuntimeError(f"{c['router_commit']}: candidate file is {base.get('id')} v{base.get('version')}")
        for n in range(1, cfg["runs"] + 1):
            spec = dict(base)
            spec["id"] = spec_id(c["tag"], n)
            spec["command"] = WRAP + list(base["command"])
            spec["run"] = {"of": f"fr-keepout@v{c['version']} (router {c['router_commit']}, its own candidate file)",
                           "task": cfg["task"], "release": cfg["evaluator"], "wave": n,
                           "wrapper": "eval/jobs/cpu_wrap.py runs the command unchanged and writes cpu.json per board"}
            f = out / "specs" / f"{spec['id'].replace('@', '-')}.json"
            write_once(f, json.dumps(spec, indent=1) + "\n")
            specs[(c["tag"], n)] = rel_to_root(f)
    trees = {"release_commit": one("rev-parse", f"{rel}^{{commit}}"), "eval": one("rev-parse", f"{rel}:eval"),
             "router": {c["router_commit"]: one("rev-parse", f"{c['router_commit']}:router")
                        for c in cfg["candidates"]}}
    if not trees["release_commit"] or not trees["eval"] or not all(trees["router"].values()):
        raise RuntimeError(f"a tree id could not be read: {trees}")
    write_once(out / "trees.json", json.dumps(trees, indent=1) + "\n")
    plans = []
    for w in range(1, cfg["runs"] + 1):
        runs = [{"spec": specs[(c["tag"], w)], "suite": s, "router_commit": c["router_commit"]}
                for c, s in wave_order(cfg, w)]
        plan = {"name": f"{cfg['name']}-w{w}", "release_commit": rel, "worktree": f"runs/wt/{cfg['name']}-w{w}",
                "cpus": cfg["cpus"], "record": rel_to_root(out / f"wave{w}-record.json"), "runs": runs}
        write_once(out / f"wave{w}.json", json.dumps(plan, indent=1) + "\n")
        plans.append(rel_to_root(out / f"wave{w}.json"))
    return {"specs": len(specs), "plans": plans, "trees": trees}


def tree_checks(cfg: dict, trees: dict, git_fn=git, e8_read=E8.read) -> dict:
    """The one reading of pre and post (rule (a)): archive trees, tree rule, status of eval/ and the orchestration."""
    rel = cfg["release_commit"]
    items = [("release_commit", f"{rel}^{{commit}}", trees["release_commit"]), ("eval@release", f"{rel}:eval",
             trees["eval"])] + [(f"router@{c}", f"{c}:router", t) for c, t in sorted(trees["router"].items())]
    arch = {}
    for name, rev, want in items:
        rc, got = git_fn("rev-parse", rev)
        got = got.strip() if rc == 0 else None
        arch[name] = {"want": want, "got": got, "ok": bool(got) and got == want}
    at_rel, work = e8_read(ROOT, rel), e8_read(ROOT, None)
    rc, st = git_fn("status", "--porcelain", "-uall", "--", *ORCH)
    lines = [ln for ln in st.splitlines() if ln.strip()] if rc == 0 else ["<git status failed>"]
    naw = [ln for ln in lines if ln[3:] not in E8.EXEMPT]
    rc_h, head = git_fn("rev-parse", "HEAD")
    tr = {"at_release": {k: at_rel.get(k) for k in SLIM}, "working": {k: work.get(k) for k in SLIM}}
    why = [f"archive {k}" for k, v in arch.items() if not v["ok"]]
    why += [f"tree rule {k}" for k, v in tr.items() if not v.get("ok")]
    why += ["not as written: " + "; ".join(naw[:5])] if naw else []
    why += ["HEAD unreadable"] if rc_h != 0 else []
    return {"archive": arch, "tree_rule": tr, "status": {"lines": lines, "not_as_written": naw},
            "head": head.strip() if rc_h == 0 else None, "tree_ok": not why, "tree_why": why}


def rows_reading(cfg: dict, wave: int) -> dict:
    """The rows' status fields of a wave: aa_runs record + each run's summary.json; files' last write."""
    out = out_dir(cfg)
    plan = json.loads((out / f"wave{wave}.json").read_text())
    rec_p = path_of(plan["record"])
    rec = json.loads(rec_p.read_text()) if rec_p.is_file() else {"runs": []}
    by_key = {(r.get("id"), r.get("suite")): r for r in rec.get("runs", [])}
    eval_root = path_of(cfg.get("eval_root", "runs/eval"))
    runs, files = [], [rec_p] if rec_p.is_file() else []
    for r in plan["runs"]:
        sid = json.loads(path_of(r["spec"]).read_text())["id"]
        rr = by_key.get((sid, r["suite"]), {})
        dest = eval_root / sid / r["suite"]
        item = {"id": sid, "suite": r["suite"], "status": rr.get("status", "missing"), "rc": rr.get("rc"),
                "rows": rr.get("rows"), "censored": rr.get("censored"), "wall_s": rr.get("wall_s"),
                "cpu_s": rr.get("cpu_s"), "load": [rr.get("load_start"), rr.get("load_end")], "error": rr.get("error")}
        if (dest / "summary.json").is_file():
            s = json.loads((dest / "summary.json").read_text())
            item["row_status"] = dict(Counter(str(x.get("status")) for x in s.get("rows", [])))
            item["meta"] = {k: s.get("meta", {}).get(k) for k in ("evaluator", "eval_commit", "suite", "canary_gate")}
            files += [f for f in (dest / "summary.json", dest / "results.jsonl") if f.is_file()]
        runs.append(item)
    load1 = [ld[0] for it in runs for ld in it["load"] if ld]
    loaded = max(load1, default=0.0) > cfg["loaded_above"]
    why = [f"{it['id']} {it['suite']} {it['status']}" for it in runs if it["status"] != "done" or "row_status" not in it]
    why += [f"LOADED: 1-min load {max(load1)} above {cfg['loaded_above']}"] if loaded else []
    return {"runs": runs, "rows_last_write": max((f.stat().st_mtime for f in files), default=0.0),
            "max_load1": max(load1, default=None), "loaded": loaded, "rows_ok": bool(runs) and not why,
            "rows_why": why}


def stamp() -> dict:
    return {"stamp": time.time(), "at": time.strftime("%Y-%m-%dT%H:%M:%S")}


def append(cfg: dict, reading: dict) -> None:
    with open(out_dir(cfg) / "readings.jsonl", "a") as f:
        f.write(json.dumps(reading) + "\n")


def post_reading(cfg: dict, wave: int, trees: dict, job_rc: int, tree_fn=tree_checks) -> dict:
    t = tree_fn(cfg, trees)
    rows = rows_reading(cfg, wave)
    why = t["tree_why"] + rows["rows_why"] + ([f"aa_runs exit {job_rc}"] if job_rc != 0 else [])
    return {"label": "post", "wave": wave, **t, "rows": rows, "job_rc": job_rc, "ok": not why, "set_aside": bool(why),
            "why": why, **stamp()}


def readings(cfg: dict) -> list[dict]:
    f = out_dir(cfg) / "readings.jsonl"
    return [json.loads(ln) for ln in f.read_text().splitlines() if ln.strip()] if f.is_file() else []


def gate_problems(recs: list[dict], last_write) -> list[str]:
    """Rule (c) on stored readings; last_write(wave) = the wave's rows files' last write, read now."""
    waves = sorted({r["wave"] for r in recs if r.get("label") == "pre" and r.get("job")})
    probs = [] if waves else ["no wave ran"]
    for w in waves:
        i = max(k for k, r in enumerate(recs) if r.get("label") == "pre" and r.get("job") and r["wave"] == w)
        posts = [r for r in recs[i + 1:] if r.get("label") == "post" and r.get("wave") == w]
        if not posts:
            probs.append(f"wave {w}: no post reading after its last job")
            continue
        q = posts[-1]
        miss = [k for k in PARTS if not q.get(k)]
        if miss:
            probs.append(f"wave {w}: post lacks {miss}")
        elif not q.get("ok") or q.get("set_aside"):
            probs.append(f"wave {w}: post names a failure: {q.get('why')}")
        elif not isinstance(q.get("stamp"), (int, float)) or q["stamp"] < last_write(w):
            probs.append(f"wave {w}: post stamped before its rows' last write")
    return probs


def run(cfg: dict, wave: int) -> int:
    out = out_dir(cfg)
    trees = json.loads((out / "trees.json").read_text())
    plan_p = out / f"wave{wave}.json"
    t0 = time.time()
    while os.getloadavg()[0] >= cfg["load_start_max"] and time.time() - t0 < cfg["wait_s"]:
        time.sleep(30)
    load = [round(x, 2) for x in os.getloadavg()]
    pre = {"label": "pre", "wave": wave, **tree_checks(cfg, trees), "load": load,
           "load_wait_s": round(time.time() - t0), **stamp()}
    pre["why"] = pre["tree_why"] + ([f"LOADED at start: {load[0]}"] if load[0] >= cfg["load_start_max"] else [])
    pre["job"] = not pre["why"]
    append(cfg, pre)
    if not pre["job"]:
        print(json.dumps({"wave": wave, "pre": "FAILED", "why": pre["why"]}))
        return 1
    rc = subprocess.run([sys.executable, str(ROOT / AA), rel_to_root(plan_p)], cwd=ROOT).returncode
    post = post_reading(cfg, wave, trees, rc)
    append(cfg, post)
    print(json.dumps({"wave": wave, "pre": "ok", "job_rc": rc, "post": "ok" if post["ok"] else "SET ASIDE",
                      "why": post["why"][:5], "runs": [f"{x['id']} {x['suite']} {x['status']}"
                                                     for x in post["rows"]["runs"]]}))
    return 0 if post["ok"] else 1


def hours(cfg: dict) -> dict:
    """Stored routing hours (sum of rows' runtime_s) and stored wall of the champion, per suite."""
    h = {}
    for s, files in cfg.get("hours_from", {}).items():
        sums = [sum(float(x.get("runtime_s") or 0) for x in json.loads(path_of(f).read_text())["rows"]) / 3600
                for f in files]
        h[s] = {"routing_h_mean": round(sum(sums) / len(sums), 3), "runs": len(sums)}
    for s, (rec, old) in cfg.get("wall_from", {}).items():
        walls = [r["wall_s"] for r in json.loads(path_of(rec).read_text())["runs"] if r.get("suite") == old
                 and r.get("wall_s")]
        h.setdefault(s, {})["wall_h_mean"] = round(sum(walls) / len(walls) / 3600, 3) if walls else None
    per_wave = {k: round(sum(len(cfg["candidates"]) * v.get(k) for v in h.values() if v.get(k) is not None), 2)
                for k in ("routing_h_mean", "wall_h_mean")}
    return {"by_suite": h, "per_wave_assuming_every_candidate_as_the_champion": per_wave, "waves": cfg["runs"]}


def check(cfg: dict) -> dict:
    out = out_dir(cfg)
    trees = json.loads((out / "trees.json").read_text())
    t = tree_checks(cfg, trees)
    dry = {}
    for w in range(1, cfg["runs"] + 1):
        r = subprocess.run([sys.executable, str(ROOT / AA), rel_to_root(out / f"wave{w}.json"), "--dry-run"],
                           cwd=ROOT, capture_output=True, text=True)
        last = (r.stdout.strip().splitlines() or ["{}"])[-1]
        d = json.loads(last) if last.startswith("{") else {}
        dry[w] = {"rc": r.returncode, "problems": d.get("problems"), "runs": d.get("runs")}
    sys.path.insert(0, str(ROOT))
    from eval.jobs import aa_runs
    man = {}
    for s in cfg["suites"]:
        m = json.loads(one("show", f"{cfg['release_commit']}:eval/suites/w1/{s}/{s}.json") or "{}")
        man[s] = {"suite_field": m.get("suite"), "boards": len(m.get("boards") or []),
                  "aa_runs_sees_boards": len(aa_runs.suite_boards(cfg["release_commit"], s))}
    ok = t["tree_ok"] and all(v["rc"] == 0 and not v["problems"] for v in dry.values()) and all(
        v["suite_field"] == s for s, v in man.items())
    return {"ok": ok, "tree_ok": t["tree_ok"], "tree_why": t["tree_why"], "head": t["head"],
            "e8_at_release": t["tree_rule"]["at_release"]["ok"], "e8_working": t["tree_rule"]["working"]["ok"],
            "dry_run": dry, "manifests": man, "hours": hours(cfg)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("mode", choices=("make", "check", "run", "gate"))
    ap.add_argument("cfg")
    ap.add_argument("--wave", type=int)
    a = ap.parse_args(argv)
    cfg = json.loads(path_of(a.cfg).read_text())
    if a.mode == "make":
        print(json.dumps(make(cfg)))
        return 0
    if a.mode == "check":
        d = check(cfg)
        print(json.dumps(d))
        return 0 if d["ok"] else 1
    if a.mode == "run":
        if not a.wave or not 1 <= a.wave <= cfg["runs"]:
            ap.error("run needs --wave K with 1 <= K <= runs")
        return run(cfg, a.wave)
    probs = gate_problems(readings(cfg), lambda w: rows_reading(cfg, w)["rows_last_write"])
    print(json.dumps({"gate": "ok" if not probs else "STOP", "problems": probs}))
    return 1 if probs else 0


if __name__ == "__main__":
    sys.exit(main())
