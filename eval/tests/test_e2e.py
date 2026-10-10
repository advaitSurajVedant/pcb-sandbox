"""End-to-end score (eval/e2e.py) and the placement suite runner (eval/place_suite.py). The router is stubbed: no
real routing in pytest. e6 draft."""
from __future__ import annotations

import json
import shutil
import sys

import pytest

from eval import e2e, place_suite
from eval.tests import p0_fixtures


@pytest.fixture(scope="module")
def fx(tmp_path_factory):
    return p0_fixtures.build(tmp_path_factory.mktemp("p0e2e"))


class Router:
    """Stands in for e2e.route: records its calls and hands back a copy of the placed board as the routed one."""

    def __init__(self, status="ok", write=True):
        self.calls, self.status, self.write = [], status, write

    def __call__(self, placed, work, pin):
        self.calls.append({"placed": placed, "pin": pin})
        out = work / "routed.kicad_pcb"
        if self.write:
            shutil.copyfile(placed, out)
        return {"status": self.status, "wall_s": 12.5, "routed": out if self.write else None}


FAKE_TIERS = {"evaluator": "e5", "T0_integrity_ok": True, "T1_shorts": 0, "T2_legal_completion": 1.0,
              "T3_drc_errors": 0, "T4_constraint_violations": None, "T5_wl_ratio": 1.7, "T5_vias": 4,
              "T5_runtime_s": 12.5, "clean_pass": True, "flags": [],
              "detail": {"wirelength_mm": 123.4, "hpwl_mm": 72.6, "required": 9, "unconnected_raw": 0}}


@pytest.fixture
def fake_tiers(monkeypatch):
    seen = []

    def tiers(inp, routed, runtime_s=None, reference=None):
        seen.append({"input": inp, "routed": routed, "runtime_s": runtime_s, "reference": reference})
        return json.loads(json.dumps(FAKE_TIERS))

    monkeypatch.setattr(e2e.metrics, "tiers", tiers)
    monkeypatch.setattr(e2e, "keep_routed_drc", lambda *a, **k: None)
    return seen


def test_pin_default_is_the_screening_router():
    man = json.loads(place_suite.MANIFEST.read_text()) if place_suite.MANIFEST.exists() else None
    p = e2e.INNER_ROUTER
    assert (p["commit"], p["budget_s"], p["seed"]) == ("6263c98", 300.0, 0)
    if man:  # data/ is the builder's; the manifest names the router the suite was screened with
        assert man["screening_router"]["commit"] == p["commit"]
        assert man["screening_router"]["budget_s_per_board"] == p["budget_s"]
    assert e2e.pin()["name"] == p["name"] and e2e.pin("abc1234")["name"] == "router@abc1234"
    assert e2e.pin(budget_s=60, seed=3)["budget_s"] == 60.0 and e2e.pin(seed=3)["seed"] == 3


@pytest.mark.parametrize("name", ["outside", "fixed_moved"])
def test_p0_fail_is_void_and_the_router_is_not_run(fx, fake_tiers, tmp_path, name):
    router = Router()
    row = e2e.score(fx["cases"]["input"], fx["fixed"], fx["cases"][name], tmp_path, route_fn=router)
    assert row["P0_ok"] is False and row["P0_reasons"]
    assert row["tiers"]["T2_legal_completion"] == 0.0 and row["tiers"]["T0_integrity_ok"] is False
    assert row["tiers"]["clean_pass"] is False and "P0" in row["tiers"]["flags"]
    assert router.calls == [] and fake_tiers == [] and row["router"] is None
    assert not e2e.brief(row)["clean"]


def test_missing_placed_board_is_a_p0_failure(fx, fake_tiers, tmp_path):
    router = Router()
    row = e2e.score(fx["cases"]["input"], fx["fixed"], None, tmp_path, route_fn=router, void_reason="placer exit 3")
    assert row["P0_ok"] is False and row["P0_reasons"] == ["placer exit 3"]
    assert row["tiers"]["T2_legal_completion"] == 0.0 and row["tiers"]["T0_integrity_ok"] is False
    row = e2e.score(fx["cases"]["input"], fx["fixed"], tmp_path / "nothing.kicad_pcb", tmp_path, route_fn=router)
    assert row["P0_reasons"] == ["no placed board"] and router.calls == []


def test_p0_pass_routes_once_with_the_pin_and_returns_the_tiers(fx, fake_tiers, tmp_path):
    router = Router()
    placed = fx["cases"]["reference"]
    row = e2e.score(fx["cases"]["input"], fx["fixed"], placed, tmp_path, route_fn=router)
    assert row["P0_ok"] is True and row["P0_reasons"] == []
    assert len(router.calls) == 1
    pin = router.calls[0]["pin"]
    assert (pin["commit"], pin["eval_commit"], pin["budget_s"], pin["seed"]) == ("6263c98", "55827e7", 300.0, 0)
    assert row["inner_router"]["commit"] == "6263c98" and row["inner_router"]["budget_s"] == 300.0
    # T0..T5 come from metrics.tiers with the PLACED board as the router's input, the routed board and the wall time
    assert len(fake_tiers) == 1
    seen = fake_tiers[0]
    assert seen["input"] == placed.resolve() and seen["routed"] == tmp_path.resolve() / "routed.kicad_pcb"
    assert seen["runtime_s"] == 12.5 and seen["reference"] is None
    t = row["tiers"]
    assert {k: t[k] for k in FAKE_TIERS if k != "detail"} == {k: v for k, v in FAKE_TIERS.items() if k != "detail"}
    assert t["T5_length_mm"] == 123.4  # absolute routed length
    assert "unconnected_raw" not in t["detail"] and t["detail"]["required"] == 9
    assert e2e.brief(row)["clean"] is True
    assert (tmp_path / "p0.json").exists() and (tmp_path / "p0_drc.json").exists()


def test_pin_overrides_reach_the_router(fx, fake_tiers, tmp_path):
    router = Router()
    e2e.score(fx["cases"]["input"], fx["fixed"], fx["cases"]["reference"], tmp_path, pin=e2e.pin("abc1234", budget_s=60),
              route_fn=router)
    assert router.calls[0]["pin"]["commit"] == "abc1234" and router.calls[0]["pin"]["budget_s"] == 60.0


@pytest.mark.parametrize("status,write", [("timeout", True), ("exit 2", False), ("ok", False)])
def test_router_failure_is_an_error_row_never_a_pass(fx, fake_tiers, tmp_path, status, write):
    row = e2e.score(fx["cases"]["input"], fx["fixed"], fx["cases"]["reference"], tmp_path,
                    route_fn=Router(status, write))
    t = row["tiers"]
    assert row["P0_ok"] is True and fake_tiers == []
    assert t["T0_integrity_ok"] is False and t["T2_legal_completion"] is None and "error" in t["flags"]
    assert t["clean_pass"] is False and row["router"]["status"] == status


def test_tree_holds_router_and_eval_of_their_commits(tmp_path):
    p = e2e.INNER_ROUTER
    d = e2e.tree(p["commit"], p["eval_commit"], root=tmp_path)
    info = json.loads((d / ".tree.json").read_text())
    assert info["router_commit"].startswith(p["commit"]) and info["eval_commit"].startswith(p["eval_commit"])
    assert (d / "router" / "fr_keepout" / "__main__.py").is_file() and (d / "eval" / "metrics.py").is_file()
    assert (d / "eval" / "VERSION").read_text().split()[0] == "e5" and (d / "tools" / "kicad-cli").is_file()
    assert not (d / "router" / "place").exists()  # the main tree's newer router/ is not in it
    assert e2e.tree(p["commit"], p["eval_commit"], root=tmp_path) == d  # reused, verified again
    (d / "router" / "fr_keepout" / "__main__.py").write_text("# edited\n")
    (d / "router" / "extra.py").write_text("x = 1\n")
    with pytest.raises(e2e.TreeError, match="2 files differ"):
        e2e.tree(p["commit"], p["eval_commit"], root=tmp_path)


def test_cpu_helpers():
    assert place_suite.parse_cpus("8-11,24,26-27") == [8, 9, 10, 11, 24, 26, 27]
    assert place_suite.parse_cpus(None) == []
    cpus = place_suite.parse_cpus("8-15,24-31")
    groups = place_suite.cpu_groups(cpus, 2, siblings=lambda c: str(c % 16))
    assert groups == [{8, 9, 10, 11, 24, 25, 26, 27}, {12, 13, 14, 15, 28, 29, 30, 31}]
    assert place_suite.cpu_groups([0, 1], 4, siblings=str) == [{0}, {1}]


# ---------------------------------------------------------------- the suite runner

def _suite(tmp_path, fx, ids=("b1", "b2", "b3", "empty")):
    root = tmp_path / "boards"
    for bid in ids:
        d = root / bid
        d.mkdir(parents=True)
        for src, dst in (("input", "input"), ("reference", "reference")):
            shutil.copyfile(fx["cases"][src], d / f"{dst}.kicad_pcb")
            shutil.copyfile(fx["cases"][src].with_suffix(".kicad_pro"), d / f"{dst}.kicad_pro")
        shutil.copyfile(fx["fixed"], d / "fixed.json")
    man = tmp_path / "place-test.json"
    man.write_text(json.dumps({"name": "place-test", "ids": list(ids),
                               "boards": [{"id": b, "free": 0 if b == "empty" else 5} for b in ids]}))
    return man, root


class Scorer:
    def __init__(self, t2=1.0, p0=True):
        self.calls, self.t2, self.p0 = [], t2, p0

    def __call__(self, input_board, fixed, placed, work, pin=None, void_reason=None):
        self.calls.append({"board": work.name, "placed": placed, "pin": pin, "void": void_reason})
        ok = self.p0 and placed is not None
        t = json.loads(json.dumps(FAKE_TIERS)) if ok else e2e.void_tiers(["P0", "T0"], 0.0)
        t["T2_legal_completion"] = self.t2 if ok else 0.0
        t["clean_pass"] = ok and self.t2 == 1.0
        return {"P0_ok": ok, "P0_reasons": [] if ok else [void_reason or "stub"], "router": {"status": "ok"} if ok
                else None, "tiers": t}


def test_runner_reference_mode_resumes_and_skips_the_board_without_free_parts(fx, tmp_path):
    man, root = _suite(tmp_path, fx)
    out = tmp_path / "out"
    s1, kw = Scorer(), {"manifest": man, "boards_root": root, "out_root": out}
    a = place_suite.run("human", "reference", boards=["b1", "empty"], score_fn=s1, **kw)
    assert a["n"] == 1 and a["scored_now"] == 1 and a["skipped_no_free_part"] == ["empty"]
    assert [c["board"] for c in s1.calls] == ["b1"] and s1.calls[0]["placed"] == root / "b1" / "reference.kicad_pcb"
    assert s1.calls[0]["pin"]["commit"] == "6263c98"
    s2 = Scorer(t2=0.5)
    b = place_suite.run("human", "reference", score_fn=s2, **kw)
    assert sorted(c["board"] for c in s2.calls) == ["b2", "b3"]  # b1 has its row: not scored again
    rows = place_suite.read_rows(out / "human" / "place-test" / "rows.jsonl")
    assert sorted(r["board"] for r in rows) == ["b1", "b2", "b3"] and all(r["sha256"]["input"] for r in rows)
    assert b == {"id": "human", "suite": "place-test", "source": "reference", "n": 3, "P0_fails": 0, "T0_fails": 0,
                 "T1_above_0": 0, "mean_T2": round(2.0 / 3, 6), "clean": 1, "placer_failed": [],
                 "router_failed": [], "censored": [],
                 "scorer_errors": [], "scored_now": 2, "skipped_no_free_part": ["empty"], "rows": b["rows"]}
    s3 = Scorer()
    c = place_suite.run("human", "reference", score_fn=s3, **kw)
    assert s3.calls == [] and c["scored_now"] == 0 and c["n"] == 3
    with pytest.raises(ValueError, match="another run"):  # the same id with another pin is not a resume
        place_suite.run("human", "reference", score_fn=s3, pin=e2e.pin(budget_s=60), **kw)
    with pytest.raises(ValueError, match="not in place-test"):
        place_suite.run("human2", "reference", boards=["nope"], score_fn=s3, **kw)


def test_runner_placer_mode_runs_the_command_and_voids_failures(fx, tmp_path):
    man, root = _suite(tmp_path, fx, ids=("b1",))
    kw = {"manifest": man, "boards_root": root, "out_root": tmp_path / "out", "commit": "HEAD"}
    tree = tmp_path / "tree"
    tree.mkdir()
    py = sys.executable
    copy = [py, "-c", "import shutil,sys; shutil.copyfile(sys.argv[1], sys.argv[3]); open(sys.argv[2]).read()",
            "INPUT.kicad_pcb", "FIXED.json", "OUT.kicad_pcb"]
    cases = {"good": (copy, "ok"), "fails": ([py, "-c", "import sys; sys.exit(3)", "OUT.kicad_pcb"], "exit 3"),
             "silent": ([py, "-c", "pass"], "no board"),
             "slow": ([py, "-c", "import time; time.sleep(30)"], "timeout")}
    for name, (cmd, status) in cases.items():
        sc = Scorer()

        def place_fn(src, work, tree_dir, template, cap_s, _tree=tree):
            return place_suite.place(src, work, _tree, template, 1.0 if name == "slow" else cap_s)

        s = place_suite.run(f"cand-{name}", "placer", cmd=cmd, score_fn=sc, place_fn=place_fn, **kw)
        row = place_suite.read_rows(tmp_path / "out" / f"cand-{name}" / "place-test" / "rows.jsonl")[0]
        assert row["placer"]["status"] == status
        if status == "ok":
            placed = sc.calls[0]["placed"]
            assert placed.name == "placed.kicad_pcb" and placed.with_suffix(".kicad_pro").exists()
            assert row["P0_ok"] and s["P0_fails"] == 0 and row["sha256"]["placed"] == row["sha256"]["input"]
        else:  # exits non-zero, writes no board or hits the cap: a P0 failure, T2 = 0, a T0 failure
            assert sc.calls[0]["placed"] is None and sc.calls[0]["void"] == f"placer {status}"
            assert not row["P0_ok"] and row["P0_reasons"] == [f"placer {status}"]
            assert s["P0_fails"] == 1 and s["T0_fails"] == 1 and s["mean_T2"] == 0.0 and s["clean"] == 0


def test_runner_scorer_error_is_a_failed_row(fx, tmp_path):
    man, root = _suite(tmp_path, fx, ids=("b1",))

    def boom(*a, **k):
        raise RuntimeError("kaput")

    s = place_suite.run("err", "reference", manifest=man, boards_root=root, out_root=tmp_path / "out", score_fn=boom)
    assert s["n"] == 1 and s["P0_fails"] == 1 and s["T0_fails"] == 1 and s["clean"] == 0
    assert s["scorer_errors"] == ["b1"] and s["mean_T2"] == 0.0
