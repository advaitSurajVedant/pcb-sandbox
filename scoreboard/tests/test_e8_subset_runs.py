"""scoreboard/tools/e8_subset_runs.py on made-up rows: no git writes, no worktree, no routing (pcb-2kal)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import e8_subset_runs as S  # noqa: E402

REL = "36bcfe2"
CFG = {"release_commit": REL, "out": "x"}
TREES = {"release_commit": "c0", "eval": "e0", "router": {"f5d8428": "r1", "61c105b": "r2"}}
MANI = {"suite": "dev-v1-w1", "boards": [{"id": "synth-L0-1"}, {"id": "synth-L0-2"}, {"id": "real-a"}]}


def fake_git(calls):
    def g(*a, check=True):
        calls.append(a)
        if a[:1] == ("show",) and a[1] == f"{REL}:eval/suites/w1/dev-v1-w1/dev-v1-w1.json":
            return json.dumps(MANI)
        return ""
    return g


def fake_preflight(plan):
    return [], [{**r, "id": f"id-{i}", "suite_dir": r["suite"], "dest": f"runs/eval/id-{i}/{r['suite']}"}
                for i, r in enumerate(plan["runs"])]


def plan_of(boards, router="f5d8428", suite="dev-v1-w1", rel=REL):
    return {"name": "t", "release_commit": rel, "worktree": "runs/wt/t", "record": "r.json", "cfg": "c",
            "readings": "x.jsonl", "runs": [{"spec": "s.json", "suite": suite, "router_commit": router,
                                             "boards": boards}]}


def probs(plan, calls=None):
    calls = [] if calls is None else calls
    return S.plan_problems(plan, CFG, TREES, git_fn=fake_git(calls), preflight=fake_preflight)[0]


def test_known_boards_pass_and_keep_boards():
    p, runs = S.plan_problems(plan_of(["synth-L0-1", "real-a"]), CFG, TREES, git_fn=fake_git([]),
                              preflight=fake_preflight)
    assert p == [] and runs[0]["boards"] == ["synth-L0-1", "real-a"]


def test_unknown_board_refused():
    assert any("not in the w1 suite" in x for x in probs(plan_of(["synth-L0-1", "nope"])))


@pytest.mark.parametrize("boards", [["synth-L0-1", "synth-L0-1"], [], None, ["synth-L0-1,real-a"]])
def test_repeat_empty_missing_or_comma_refused(boards):
    assert probs(plan_of(boards))


def test_w1_path_read_at_the_release_commit():
    calls = []
    assert probs(plan_of(["real-a"]), calls) == []
    shows = [c[1] for c in calls if c[0] == "show"]
    assert shows == [f"{REL}:eval/suites/w1/dev-v1-w1/dev-v1-w1.json"]


def test_suite_without_w1_manifest_refused():
    assert any("no eval/suites/w1/dev-v2-w1" in x for x in probs(plan_of(["real-a"], suite="dev-v2-w1")))


def test_other_release_and_unknown_router_refused():
    assert any("not the cfg's" in x for x in probs(plan_of(["real-a"], rel="fdd5eef")))
    assert any("not in trees.json" in x for x in probs(plan_of(["real-a"], router="abc1234")))


def tree_git(status_lines, calls):
    def g(*a):
        calls.append(a)
        if a[0] == "rev-parse":
            rev = a[1]
            if rev == "HEAD":
                return 0, "h"
            if rev.endswith("^{commit}"):
                return 0, TREES["release_commit"]
            if rev.endswith(":eval"):
                return 0, TREES["eval"]
            return 0, TREES["router"][rev.split(":")[0]]
        if a[0] == "status":
            return 0, "\n".join(status_lines)
        return 1, ""
    return g


def test_tree_reading_adds_self_to_status_and_passes_clean():
    calls = []
    t = S.tree_reading(CFG, TREES, git_fn=tree_git([], calls), e8_read=lambda root, rel: {"ok": True})
    st = [c for c in calls if c[0] == "status"][0]
    assert t["tree_ok"] and all(f in st for f in S.SELF) and "eval" in st


def test_dirty_tree_refused():
    t = S.tree_reading(CFG, TREES, git_fn=tree_git(["?? scoreboard/tools/e8_subset_runs.py"], []),
                       e8_read=lambda root, rel: {"ok": True})
    assert not t["tree_ok"] and any("not as written" in w for w in t["tree_why"])


def test_main_refuses_a_dirty_tree_before_any_worktree(tmp_path, monkeypatch):
    plan = plan_of(["real-a"])
    plan["readings"] = str(tmp_path / "readings.jsonl")
    pf = tmp_path / "plan.json"
    pf.write_text(json.dumps(plan))
    monkeypatch.setattr(S.AA, "load_plan", lambda p: plan)
    monkeypatch.setattr(S.W, "path_of", lambda rel: pf)
    monkeypatch.setattr(S.W, "out_dir", lambda cfg: tmp_path)
    (tmp_path / "trees.json").write_text(json.dumps(TREES))
    pf.write_text(json.dumps(CFG))
    monkeypatch.setattr(S, "plan_problems", lambda *a, **k: ([], fake_preflight(plan)[1]))
    monkeypatch.setattr(S, "tree_reading", lambda *a, **k: {"tree_ok": False, "tree_why": ["not as written: x"]})

    def no_git(*a, **k):
        raise AssertionError(f"git called: {a}")
    monkeypatch.setattr(S.AA, "git", no_git)
    monkeypatch.setattr(S.AA, "one_run", no_git)
    assert S.main([str(pf)]) == 1
    rec = [json.loads(x) for x in (tmp_path / "readings.jsonl").read_text().splitlines()]
    assert rec[0]["label"] == "pre" and rec[0]["tree_ok"] is False and len(rec) == 1


def test_rows_problems_needs_done_and_exact_boards():
    runs = [{"id": "a", "suite": "s", "boards": ["x", "y"]}]
    good = {"runs": [{"id": "a", "suite": "s", "status": "done", "rows": 2, "boards": ["y", "x"]}]}
    assert S.rows_problems(runs, good) == []
    bad = {"runs": [{"id": "a", "suite": "s", "status": "done", "rows": 1, "boards": ["x"]}]}
    assert S.rows_problems(runs, bad) and S.rows_problems(runs, {"runs": []})
