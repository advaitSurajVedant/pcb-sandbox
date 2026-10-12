"""pcb-0rb6: toy geometry for scripts/corridor_overlay.py (classify_rows) and scripts/corridor_pcbnew.py (the worker)."""
import json
import subprocess
import sys
import uuid
from pathlib import Path

import pytest

sys.path.insert(0, ".")
sys.path.insert(0, "scripts")
import corridor_overlay as co  # noqa: E402

HEAD = """(kicad_pcb (version 20240108) (generator "pcbnew") (generator_version "9.0")
 (general (thickness 1.6) (legacy_teardrops no))
 (paper "A4")
 (layers (0 "F.Cu" signal) (31 "B.Cu" signal) (36 "B.SilkS" user) (37 "F.SilkS" user) (38 "B.Mask" user) (39 "F.Mask" user)
  (44 "Edge.Cuts" user))
 (setup (pad_to_mask_clearance 0))
 (net 0 "") (net 1 "A") (net 2 "B")
"""
EDGE = "".join(
    f' (gr_line (start {a} {b}) (end {c} {d}) (stroke (width 0.1) (type default)) (layer "Edge.Cuts") (uuid "{uuid.uuid4()}"))\n'
    for a, b, c, d in [(0, 0, 40, 0), (40, 0, 40, 30), (40, 30, 0, 30), (0, 30, 0, 0)])


def fp(ref, x, y, num, net, name):
    return (f' (footprint "T" (layer "F.Cu") (uuid "{uuid.uuid4()}") (at {x} {y})\n'
            f'  (property "Reference" "{ref}" (at 0 0) (layer "F.SilkS") (uuid "{uuid.uuid4()}"))\n'
            f'  (pad "{num}" smd rect (at 0 0) (size 1.6 1.6) (layers "F.Cu" "F.Mask") (net {net} "{name}") '
            f'(uuid "{uuid.uuid4()}")))\n')


def seg(x1, y1, x2, y2, net):
    return (f' (segment (start {x1} {y1}) (end {x2} {y2}) (width 0.25) (layer "F.Cu") (net {net}) '
            f'(uuid "{uuid.uuid4()}"))\n')


def board(extra_pads=(), tracks=()):
    s = HEAD + EDGE + fp("P1", 10, 10, 1, 1, "A") + fp("P2", 20, 10, 1, 1, "A")
    s += fp("Q1", 15, 5, 1, 2, "B") + fp("Q2", 15, 15, 1, 2, "B")
    for ref, x, y in extra_pads:
        s += fp(ref, x, y, 1, 2, "B")
    for t in tracks:
        s += t
    return s + ")\n"


def run_case(tmp_path, routed_text, human_text):
    r, h, i = tmp_path / "routed.kicad_pcb", tmp_path / "human.kicad_pcb", tmp_path / "input.kicad_pcb"
    r.write_text(routed_text)
    h.write_text(human_text)
    i.write_text(board())
    from eval import drc, metrics

    rep = drc.run(r, rules_from=i, severity_overrides=metrics.POLICY, return_report=True)["report"]
    un = [u for u in rep["unconnected_items"] if len(u["items"]) == 2 and "[A]" in u["items"][0]["description"]]
    assert len(un) == 1
    job = {"routed": str(r), "human": str(h), "inp": str(i), "overlay": str(tmp_path / "overlay.kicad_pcb"),
           "rows": [{"i": 0, "net": "A", "ua": un[0]["items"][0]["uuid"], "ub": un[0]["items"][1]["uuid"]}]}
    (tmp_path / "job.json").write_text(json.dumps(job))
    cp = subprocess.run(["/usr/bin/python3", "scripts/corridor_pcbnew.py", str(tmp_path / "job.json"), str(tmp_path / "out.json")],
                        capture_output=True, text=True)
    assert cp.returncode == 0, cp.stdout + cp.stderr
    w = json.loads((tmp_path / "out.json").read_text())
    row = w["rows"][0]
    assert row["status"] == "ok", row
    (tmp_path / "overlay.kicad_pcb").write_text(co.overlay_text(r.read_text(), w["adds"]))
    row["closed"] = co.close_rows(tmp_path / "job.json", tmp_path / "out.json", tmp_path / "closed.json")[0]
    rep2 = drc.run(tmp_path / "overlay.kicad_pcb", rules_from=i, severity_overrides=metrics.POLICY, return_report=True)["report"]
    viol = [{"type": v["type"], "items": [x["uuid"] for x in v["items"]]} for v in rep2["violations"] if v["severity"] == "error"]
    added = {0: set(row["added"])}
    c, _, _ = co.classify_rows([0], added, viol, w["items"])[0]
    return c if c is not None else ("FREE" if row["closed"] else "STILL-OPEN")


@pytest.fixture(scope="module")
def have_kicad():
    if not Path("/usr/bin/python3").exists():
        pytest.skip("no system python")
    cp = subprocess.run(["/usr/bin/python3", "-c", "import pcbnew; print(pcbnew.Version())"], capture_output=True, text=True)
    if "9.0.8" not in cp.stdout:
        pytest.skip("pcbnew 9.0.8 not available")


def test_classify_rows_pure():
    items = {"a1": ["seg", "A", "ADDED"], "t1": ["seg", "B", True], "p1": ["pad", "B", False], "a2": ["seg", "A", "ADDED"]}
    res = co.classify_rows([0, 1, 2, 3], {0: {"a1"}, 1: set(), 2: {"a2"}, 3: set()},
                           [{"type": "clearance", "items": ["a1", "t1"]}, {"type": "clearance", "items": ["a2", "p1"]}], items)
    assert res[0][0] == "TAKEN" and res[0][1] == ["B"]
    assert res[2][0] == "RULES"
    assert res[1][0] is None


def test_toy_free_taken_rules(tmp_path, have_kicad):
    human = board(tracks=[seg(10, 10, 20, 10, 1)])
    free = tmp_path / "free"
    free.mkdir()
    assert run_case(free, board(), human) == "FREE"
    taken = tmp_path / "taken"
    taken.mkdir()
    blocker = seg(15, 5, 15, 15, 2)
    assert run_case(taken, board(tracks=[blocker]), human) == "TAKEN"
    rules = tmp_path / "rules"
    rules.mkdir()
    # a pad of net B sits on the path in the router's input (and so in both boards): the path is not legal under its rules
    assert run_case(rules, board(extra_pads=[("Q3", 15, 10)]), board(extra_pads=[("Q3", 15, 10)], tracks=[seg(10, 10, 20, 10, 1)])) == "RULES"


def test_tables_part_b_reads_part_b_rows_and_divides_by_35():
    import corridor_tables as ct

    conn = [{"part": "B", "board": "X", "class": "SAME-RULES"}, {"part": "B", "board": "X", "class": "SAME-RULES"},
            {"part": "B", "board": "X", "class": "ZONE-NET"}, {"part": "B", "board": "Y", "class": "SAME-RULES"}]
    totals = {"X": 10, "Y": 5}
    rowsj = {"X": {"rows": [{"i": 0, "class": "FREE"}, {"i": 1, "class": "TAKEN"}]}, "Y": {"rows": [{"i": 0, "class": "TAKEN"}]}}
    ids = {"b" + str(k) for k in range(33)} | {"X", "Y"}
    assert len(ids) == 35
    s = ct.build_b(conn, totals, rowsj, ids)
    assert s["all"]["class_rows"] == {"FREE": 1, "TAKEN": 2}
    assert abs(s["all"]["reach"]["TAKEN"] - (1 / 10 + 1 / 5) / 35) < 1e-4
    assert s["other_classes_per_board"] == {"X": {"ZONE-NET": 1}}
    assert s["word"] == "TAKEN"
