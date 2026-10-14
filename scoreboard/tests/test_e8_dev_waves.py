"""scoreboard/tools/e8_dev_waves.py on made-up readings and rows of the e7 shape; nothing routed (release plan, WAVE
READINGS (d): the e7 post shape must stop the gate, the full post passes, a failing tree reading at post sets the
wave aside). make() reads the real candidate files at f5d8428 and 61c105b and writes only under tmp_path."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard" / "tools"))
import e8_dev_waves as W  # noqa: E402

CANDS = [{"tag": "v21", "router_commit": "f5d8428", "version": 21},
         {"tag": "v25", "router_commit": "61c105b", "version": 25}]


def cfg_of(tmp_path, **kw):
    c = {"name": "t", "task": "test", "evaluator": "e8", "release_commit": "36bcfe2", "out": str(tmp_path / "out"),
         "eval_root": str(tmp_path / "eval"), "cpus": [0], "suites": ["dev-v2-w1", "dev-v1-w1"], "candidates": CANDS,
         "runs": 3, "load_start_max": 6, "loaded_above": 21.4, "wait_s": 0}
    c.update(kw)
    return c


def pre(w):
    return {"label": "pre", "wave": w, "job": True, "stamp": 1.0, "archive": {"a": {"ok": True}},
            "tree_rule": {"at_release": {"ok": True}}, "status": {"lines": [], "not_as_written": []}}


def full_post(w, stamp=10.0, ok=True):
    return {"label": "post", "wave": w, "stamp": stamp, "archive": {"eval@release": {"ok": True}},
            "tree_rule": {"at_release": {"ok": True}, "working": {"ok": True}},
            "status": {"lines": [], "not_as_written": []}, "ok": ok, "set_aside": not ok,
            "why": [] if ok else ["archive eval@release"]}


def e7_post(w):  # what an e7 recorder stored after a wave: git status of eval/ + the rows' status fields only
    return {"label": "post", "wave": w, "stamp": 10.0, "eval_status": "", "rows": {"done": 56}, "ok": True}


def test_gate_stops_on_the_e7_post_shape():
    probs = W.gate_problems([pre(1), e7_post(1)], lambda w: 5.0)
    assert len(probs) == 1 and "lacks" in probs[0] and "archive" in probs[0]


def test_gate_passes_with_the_full_post():
    assert W.gate_problems([pre(1), full_post(1), pre(2), full_post(2)], lambda w: 5.0) == []


def test_gate_stops_on_a_wave_without_its_post_and_on_no_wave():
    probs = W.gate_problems([pre(1), full_post(1), pre(2)], lambda w: 5.0)
    assert probs == ["wave 2: no post reading after its last job"]
    assert W.gate_problems([], lambda w: 5.0) == ["no wave ran"]


def test_gate_stops_on_a_post_stamped_before_the_rows_last_write():
    probs = W.gate_problems([pre(1), full_post(1, stamp=4.0)], lambda w: 5.0)
    assert probs == ["wave 1: post stamped before its rows' last write"]


def test_gate_reads_the_last_job_of_a_wave_only():
    recs = [pre(1), full_post(1, ok=False), pre(1), full_post(1)]
    assert W.gate_problems(recs, lambda w: 5.0) == []
    assert "names a failure" in W.gate_problems(recs[:2], lambda w: 5.0)[0]


def fake_git(trees, status=""):
    def g(*a):
        if a[0] == "rev-parse":
            rev = a[1]
            if rev == "HEAD":
                return 0, "h" * 40 + "\n"
            if rev.endswith("^{commit}"):
                return 0, trees["release_commit"] + "\n"
            if rev.endswith(":eval"):
                return 0, trees["eval"] + "\n"
            return 0, trees["router"].get(rev.split(":")[0], "x") + "\n"
        if a[0] == "status":
            return 0, status
        raise AssertionError(a)
    return g


TREES = {"release_commit": "r" * 40, "eval": "e" * 40, "router": {"f5d8428": "a" * 40, "61c105b": "b" * 40}}


def e8_ok(root, rev):
    return {"ok": True, "read": rev or "working files"}


def test_tree_checks_pass_fail_and_the_releases_exemption(tmp_path):
    cfg = cfg_of(tmp_path)
    t = W.tree_checks(cfg, TREES, fake_git(TREES, " M eval/RELEASES\n"), e8_ok)
    assert t["tree_ok"] and t["status"]["not_as_written"] == [] and t["head"] == "h" * 40
    assert set(t["archive"]) == {"release_commit", "eval@release", "router@61c105b", "router@f5d8428"}
    t = W.tree_checks(cfg, TREES, fake_git(TREES, " M eval/metrics.py\n"), e8_ok)
    assert not t["tree_ok"] and t["status"]["not_as_written"] == [" M eval/metrics.py"]
    moved = {**TREES, "router": {**TREES["router"], "61c105b": "c" * 40}}
    t = W.tree_checks(cfg, TREES, fake_git(moved), e8_ok)
    assert t["tree_why"] == ["archive router@61c105b"]
    t = W.tree_checks(cfg, TREES, fake_git(TREES), lambda root, rev: {"ok": rev is not None})
    assert t["tree_why"] == ["tree rule working"]


def made_up_wave(tmp_path, cfg, load_end=(3.0, 3.0, 3.0)):
    """One wave plan, its aa_runs record and the run folders' summary.json, all of the e7 shape."""
    out, ev = Path(cfg["out"]), Path(cfg["eval_root"])
    runs, recs = [], []
    for c, s in W.wave_order(cfg, 1):
        sid = W.spec_id(c["tag"], 1)
        sp = out / "specs" / f"{sid}.json"
        sp.parent.mkdir(parents=True, exist_ok=True)
        sp.write_text(json.dumps({"id": sid}))
        runs.append({"spec": str(sp), "suite": s, "router_commit": c["router_commit"]})
        recs.append({"id": sid, "suite": s, "status": "done", "rc": 0, "rows": 2, "censored": [],
                     "load_start": [2.0, 2.0, 2.0], "load_end": list(load_end)})
        d = ev / sid / s
        d.mkdir(parents=True)
        (d / "summary.json").write_text(json.dumps({"meta": {"evaluator": "e8", "suite": s},
                                                    "rows": [{"board": "a", "status": "ok"},
                                                             {"board": "b", "status": "timeout"}]}))
    (out / "wave1.json").write_text(json.dumps({"record": str(out / "wave1-record.json"), "runs": runs}))
    (out / "wave1-record.json").write_text(json.dumps({"runs": recs}))


def ok_tree(cfg, trees):
    return {"archive": {"x": {"ok": True}}, "tree_rule": {"at_release": {"ok": True}}, "status": {"lines": []},
            "head": "h", "tree_ok": True, "tree_why": []}


def test_post_on_made_up_rows_passes_and_the_gate_reads_it(tmp_path):
    cfg = cfg_of(tmp_path)
    made_up_wave(tmp_path, cfg)
    post = W.post_reading(cfg, 1, TREES, 0, tree_fn=ok_tree)
    assert post["ok"] and not post["set_aside"]
    assert [r["row_status"] for r in post["rows"]["runs"]] == [{"ok": 1, "timeout": 1}] * 4
    W.append(cfg, {**pre(1)})
    W.append(cfg, post)
    lw = lambda w: W.rows_reading(cfg, w)["rows_last_write"]  # noqa: E731
    assert W.gate_problems(W.readings(cfg), lw) == []


def test_a_failing_tree_reading_at_post_sets_the_wave_aside(tmp_path):
    cfg = cfg_of(tmp_path)
    made_up_wave(tmp_path, cfg)
    bad = lambda cfg, trees: {**ok_tree(cfg, trees), "tree_ok": False, "tree_why": ["tree rule working"]}  # noqa
    post = W.post_reading(cfg, 1, TREES, 0, tree_fn=bad)
    assert post["set_aside"] and not post["ok"] and post["why"] == ["tree rule working"]
    assert "names a failure" in W.gate_problems([pre(1), post], lambda w: 0.0)[0]


def test_a_loaded_wave_or_a_failed_run_is_set_aside(tmp_path):
    cfg = cfg_of(tmp_path)
    made_up_wave(tmp_path, cfg, load_end=(22.0, 9.0, 5.0))
    post = W.post_reading(cfg, 1, TREES, 0, tree_fn=ok_tree)
    assert post["set_aside"] and post["why"] == ["LOADED: 1-min load 22.0 above 21.4"]
    rec = json.loads((Path(cfg["out"]) / "wave1-record.json").read_text())
    rec["runs"] = rec["runs"][:3]  # the job stopped before the fourth run
    (Path(cfg["out"]) / "wave1-record.json").write_text(json.dumps(rec))
    post = W.post_reading(cfg, 1, TREES, 1, tree_fn=ok_tree)
    assert post["set_aside"] and "aa_runs exit 1" in post["why"] and any("missing" in w for w in post["why"])


def test_make_writes_specs_from_each_commit_and_interleaved_waves(tmp_path):
    cfg = cfg_of(tmp_path)
    d = W.make(cfg)
    assert d["specs"] == 6 and len(d["plans"]) == 3
    out = Path(cfg["out"])
    for c in CANDS:
        base = json.loads(W.one("show", f"{c['router_commit']}:router/candidates/fr-keepout.json"))
        s = json.loads((out / "specs" / f"fr-keepout-{c['tag']}-e8-r2.json").read_text())
        assert s["id"] == f"fr-keepout@{c['tag']}-e8-r2" and s["command"] == W.WRAP + base["command"]
    w1 = json.loads((out / "wave1.json").read_text())
    w2 = json.loads((out / "wave2.json").read_text())
    assert [r["router_commit"] for r in w1["runs"]] == ["f5d8428", "61c105b"] * 2
    assert [r["router_commit"] for r in w2["runs"]] == ["61c105b", "f5d8428"] * 2
    assert [r["suite"] for r in w1["runs"]] == ["dev-v2-w1"] * 2 + ["dev-v1-w1"] * 2
    assert W.make(cfg)["specs"] == 6  # the same content again: nothing rewritten
    (out / "wave3.json").write_text("{}")
    try:
        W.make(cfg)
    except RuntimeError as e:
        assert "other content" in str(e)
    else:
        raise AssertionError("make rewrote a plan")
