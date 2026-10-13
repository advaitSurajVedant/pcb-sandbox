"""placed_check.py on made-up folders (pcb-c1ii, the lead's cases 1 to 5 of TOOLS HALF NOW, and the edges)."""
import importlib.util
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("placed_check", ROOT / "scoreboard/tools/placed_check.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)

IDS = ["b1", "b2", "b3"]


def board(d: Path, b: str, stored: bool, placed=b"PLACED", pro=b"PRO", dru=None, status="ok"):
    p = d / b / "place"
    p.mkdir(parents=True)
    (p / "input.kicad_pcb").write_bytes(b"INPUT " + b.encode())
    (p / "fixed.json").write_bytes(b"[]")
    (p / "placed.kicad_pcb").write_bytes(placed + b.encode())
    if pro is not None:
        (p / "placed.kicad_pro").write_bytes(pro)
    if dru is not None:
        (p / "placed.kicad_dru").write_bytes(dru)
    if stored:
        shutil.copyfile(p / "placed.kicad_pcb", d / b / "placed.kicad_pcb")
        for ext in C.PROJECT_EXTS:
            if (p / ("placed" + ext)).is_file():
                shutil.copyfile(p / ("placed" + ext), d / b / ("placed" + ext))
    else:
        (d / b / "place_status.json").write_text(json.dumps({"status": status, "wall_s": 1.0}))


@pytest.fixture
def tree(tmp_path):
    """Two passes and three stored runs, every file equal: 3 of 3 STANDS."""
    (tmp_path / "m.json").write_text(json.dumps({"ids": IDS}))
    for name in ("A", "B", "s1", "s2", "s3"):
        for b in IDS:
            board(tmp_path / name, b, name.startswith("s"))
    return tmp_path


def args(t: Path, out="out.json"):
    return ["--manifest", str(t / "m.json"), "--pass", f"A={t / 'A'}", "--pass", f"B={t / 'B'}",
            "--stored", str(t / "s1"), "--stored", str(t / "s2"), "--stored", str(t / "s3"), "--out", str(t / out)]


def run(t: Path, capsys, out="out.json", extra=()):
    rc = C.main(args(t, out) + list(extra))
    return rc, json.loads(capsys.readouterr().out)


def words(t: Path, out="out.json"):
    return {b: x["word"] for b, x in json.loads((t / out).read_text())["boards"].items()}


def reasons(t: Path, b: str, out="out.json"):
    return " | ".join(json.loads((t / out).read_text())["boards"][b]["reasons"])


def test_case1_every_hash_equal_stands(tree, capsys):
    rc, s = run(tree, capsys)
    assert rc == 0 and s["stands"] == 3 and s["changed"] == [] and s["composed_way"] == "open"
    assert set(words(tree).values()) == {"STANDS"}
    assert (tree / "out.changed.txt").read_bytes() == b""
    assert s["changed_sha256"] == C.sha(b"")


def test_case2_project_file_one_byte_in_one_pass_is_changed(tree, capsys):
    (tree / "B/b2/place/placed.kicad_pro").write_bytes(b"PRo")
    rc, s = run(tree, capsys)
    assert rc == 0 and s["changed"] == ["b2"] and words(tree) == {"b1": "STANDS", "b2": "CHANGED", "b3": "STANDS"}
    why = reasons(tree, "b2")
    assert "project file place/placed.kicad_pro differs" in why and "placed.kicad_pcb differs" not in why
    assert (tree / "out.changed.txt").read_bytes() == b"b2\n" and s["changed_sha256"] == C.sha(b"b2\n")


def test_case3_dru_on_one_side_only_is_changed(tree, capsys):
    (tree / "A/b1/place/placed.kicad_dru").write_bytes(b"(rule x)")
    (tree / "B/b1/place/placed.kicad_dru").write_bytes(b"(rule x)")   # both passes have it, no stored run does
    rc, s = run(tree, capsys)
    assert rc == 0 and s["changed"] == ["b1"]
    assert "project file place/placed.kicad_dru differs" in reasons(tree, "b1")


def test_case3b_dru_on_the_stored_side_only_is_changed(tree, capsys):
    for s_ in ("s1", "s2", "s3"):
        (tree / s_ / "b3/place/placed.kicad_dru").write_bytes(b"(rule x)")
        (tree / s_ / "b3/placed.kicad_dru").write_bytes(b"(rule x)")
    rc, s = run(tree, capsys)
    assert rc == 0 and s["changed"] == ["b3"] and "placed.kicad_dru differs" in reasons(tree, "b3")


def test_case4_stored_runs_differ_among_themselves_is_changed(tree, capsys):
    # the board file: stored run 2 differs from stored runs 1 and 3; the passes equal runs 1 and 3
    (tree / "s2/b1/place/placed.kicad_pcb").write_bytes(b"OTHER")
    (tree / "s2/b1/placed.kicad_pcb").write_bytes(b"OTHER")
    # a project file: stored run 3 differs on another board
    (tree / "s3/b2/place/placed.kicad_pro").write_bytes(b"PRX")
    (tree / "s3/b2/placed.kicad_pro").write_bytes(b"PRX")
    rc, s = run(tree, capsys)
    assert rc == 0 and s["changed"] == ["b1", "b2"]
    assert "place/placed.kicad_pcb differs" in reasons(tree, "b1")
    assert "project file place/placed.kicad_pro differs" in reasons(tree, "b2")


def test_case5_board_missing_from_a_pass_is_an_error_never_stands(tree, capsys):
    shutil.rmtree(tree / "B/b3")
    rc, s = run(tree, capsys)
    assert rc == 2 and s["written"] is False and "missing input" in s["error"] and "b3" in s["error"]
    assert not (tree / "out.json").exists() and not (tree / "out.changed.txt").exists()


@pytest.mark.parametrize("rel", ["A/b1/place_status.json", "A/b2/place/placed.kicad_pcb", "B/b1/place/input.kicad_pcb",
                                 "A/b3/place/fixed.json", "s2/b1/place/placed.kicad_pcb", "s3/b2/placed.kicad_pcb",
                                 "s1/b3/place/input.kicad_pcb", "m.json"])
def test_any_missing_input_is_exit_2_and_nothing_written(tree, capsys, rel):
    (tree / rel).unlink()
    rc, s = run(tree, capsys)
    assert rc == 2 and "missing input" in s["error"] and not (tree / "out.json").exists()


def test_missing_pass_or_stored_folder_and_one_pass_only(tree, capsys):
    shutil.rmtree(tree / "s2")
    assert run(tree, capsys)[0] == 2
    a = ["--manifest", str(tree / "m.json"), "--pass", f"A={tree / 'A'}", "--stored", str(tree / "s1"),
         "--out", str(tree / "o.json")]
    assert C.main(a) == 2 and "two passes" in json.loads(capsys.readouterr().out)["error"]


def test_placer_status_not_ok_is_changed_not_an_error(tree, capsys):
    (tree / "A/b2/place_status.json").write_text(json.dumps({"status": "timeout"}))
    (tree / "A/b2/place/placed.kicad_pcb").unlink()   # a placer that timed out leaves no board
    rc, s = run(tree, capsys)
    assert rc == 0 and s["changed"] == ["b2"] and "placer status in pass A: timeout" in reasons(tree, "b2")


def test_board_bytes_differ_in_one_pass_only(tree, capsys):
    (tree / "A/b3/place/placed.kicad_pcb").write_bytes(b"PLACEDb3 ")   # pass A is not pass B: not deterministic
    rc, s = run(tree, capsys)
    assert rc == 0 and s["changed"] == ["b3"] and "place/placed.kicad_pcb differs" in reasons(tree, "b3")


def test_input_or_fixed_list_differs(tree, capsys):
    (tree / "A/b1/place/input.kicad_pcb").write_bytes(b"INPUT b1 edited")
    (tree / "s1/b2/place/fixed.json").write_bytes(b"[1]")
    rc, s = run(tree, capsys)
    assert rc == 0 and s["changed"] == ["b1", "b2"]
    assert "place/input.kicad_pcb differs" in reasons(tree, "b1") and "place/fixed.json differs" in reasons(tree, "b2")


def test_stored_router_copy_is_not_the_place_copy(tree, capsys):
    (tree / "s1/b1/placed.kicad_pcb").write_bytes(b"ROUTED FROM SOMETHING ELSE")
    (tree / "s2/b2/placed.kicad_pro").write_bytes(b"OTHER RULES")
    rc, s = run(tree, capsys)
    assert rc == 0 and s["changed"] == ["b1", "b2"]
    assert "board folder's placed.kicad_pcb is not its place/placed.kicad_pcb" in reasons(tree, "b1")
    assert "board folder's project file placed.kicad_pro" in reasons(tree, "b2")


def test_more_than_the_limit_drops_the_composed_way(tree, capsys, monkeypatch):
    monkeypatch.setattr(C, "MAX_CHANGED", 1)
    (tree / "A/b1/place/placed.kicad_pro").write_bytes(b"x")
    (tree / "A/b2/place/placed.kicad_pro").write_bytes(b"x")
    rc, s = run(tree, capsys)
    assert rc == 0 and s["n_changed"] == 2 and s["composed_way"].startswith("dropped: 2 changed boards")


def test_written_once_then_check(tree, capsys):
    assert run(tree, capsys)[0] == 0
    before = (tree / "out.json").read_bytes()
    rc, s = run(tree, capsys)                       # a second write is refused
    assert rc == 1 and s["written"] is False and (tree / "out.json").read_bytes() == before
    rc, s = run(tree, capsys, extra=["--check"])
    assert rc == 0 and s["check"] == "same"
    (tree / "B/b1/place/placed.kicad_pro").write_bytes(b"moved after the list was written")
    rc, s = run(tree, capsys, extra=["--check"])
    assert rc == 1 and s["check"] == "DIFFERS" and (tree / "out.json").read_bytes() == before
    rc, s = run(tree, capsys, out="never.json", extra=["--check"])   # --check with no written list
    assert rc == 1 and not (tree / "never.json").exists()


def test_reads_no_row_file(tree, capsys):
    """A rows.jsonl or a tiers file in a folder is never opened: unreadable content changes nothing."""
    for name in ("A", "s1"):
        (tree / name / "rows.jsonl").write_bytes(b"\xff not json")
    assert run(tree, capsys)[0] == 0
    src = (ROOT / "scoreboard/tools/placed_check.py").read_text()
    code = src.split('"""', 2)[2]
    assert "rows.jsonl" not in code and "tiers" not in code and "T2" not in code


def test_project_exts_are_the_suites():
    sys.path.insert(0, str(ROOT))
    try:
        from eval import e2e
    finally:
        sys.path.remove(str(ROOT))
    assert tuple(e2e.PROJECT_EXTS) == C.PROJECT_EXTS
