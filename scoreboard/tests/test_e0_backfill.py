"""Pure parts of scoreboard/tools/e0_backfill.py on made-up rows (no KiCad, no run folder, no scorer import)."""
import hashlib
import importlib.util
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("e0_backfill", ROOT / "scoreboard/tools/e0_backfill.py")
assert _spec is not None and _spec.loader is not None
bf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bf)


def row(t1=0, t3=2, rounds=0, legal=1, types=None, capped=None):
    return {"T1_shorts": t1, "T3_drc_errors": t3,
            "detail": {"error_types": {"clearance": 2} if types is None else types, "capped_types": capped or [],
                       "kicad_version": "9.0.8", "prune_rounds": rounds, "unconnected_legal": legal}}


def got(t1=0, t3=2, unconnected=1, types=None):
    return {"T1": t1, "T3": t3, "unconnected": unconnected, "capped_types": [], "kicad_version": "9.0.8",
            "error_types": {"clearance": 2} if types is None else types}


def test_same_row():
    c = bf.compare(row(), got())
    assert c["status"] == "same" and c["T1"] and c["T3"] and c["error_types"] and c["unconnected"] is True


def test_t3_or_t1_off_by_one_differs():
    assert bf.compare(row(t3=3), got())["status"] == "differs"
    assert bf.compare(row(), got(t1=1))["status"] == "differs"
    assert bf.compare(row(), got(t3=1))["T3"] is False


def test_error_row_compares_types_only():
    c = bf.compare(row(t1=None, t3=None), got(types={"hole_to_hole": 4}))
    assert c["status"] == "error row" and c["T1"] is None and c["error_types"] is False


def test_unconnected_only_without_pruning_and_under_cap():
    assert bf.compare(row(rounds=3, legal=7), got(unconnected=1))["unconnected"] is None
    assert bf.compare(row(legal=499), got(unconnected=499))["unconnected"] is None
    c = bf.compare(row(legal=4), got(unconnected=1))
    assert c["unconnected"] is False and c["status"] == "same"  # counted beside the check, not in the status


def test_failed_drc_is_its_own_status():
    assert bf.compare(row(), {"error": "DRCError: x"}) == {"status": "drc failed"}


def test_git_blob_sha_is_gits():
    data = b"hello e0\n"
    want = subprocess.run(["git", "hash-object", "--stdin"], input=data, capture_output=True, check=True).stdout
    assert bf.git_blob_sha(data) == want.decode().strip()


def test_tree_check_finds_changed_missing_and_extra(tmp_path):
    (tmp_path / "eval").mkdir()
    (tmp_path / "tools").mkdir()
    files = {"eval/a.py": b"a = 1\n", "eval/b.py": b"b = 2\n", "tools/kicad-cli": b"#!/bin/sh\n",
             "eval/VERSION": b"e5\n"}
    listing = "\n".join(f"100644 blob {bf.git_blob_sha(d)}\t{p}" for p, d in files.items())
    for p, d in files.items():
        (tmp_path / p).write_bytes(d)
    (tmp_path / "eval/VERSION").write_bytes(b"e9\n")  # bookkeeping: not compared
    assert bf.tree_check(tmp_path, listing) == {"files": 3, "differ": [], "extra_py": []}
    (tmp_path / "eval/a.py").write_bytes(b"a = 2\n")
    (tmp_path / "eval/b.py").unlink()
    (tmp_path / "eval/extra.py").write_bytes(b"")
    assert bf.tree_check(tmp_path, listing) == {"files": 3, "differ": ["eval/a.py", "eval/b.py"],
                                                "extra_py": ["eval/extra.py"]}


def test_release_commit_reads_the_named_line(tmp_path):
    f = tmp_path / "RELEASES"
    f.write_text("# evaluator releases\ne5 aaa bbb rfc\ne6 ccc ddd rfc\np1 eee fff rfc\n")
    assert bf.release_commit("e5", f) == "aaa" and bf.release_commit("e6", f) == "ccc"
    assert bf.release_commit("e7", f) is None


def test_count_lists_only_what_differs():
    def entry(stored, g):
        t = {k: v for k, v in stored.items() if k != "detail"}
        return {"tiers": t, "recount": g | {"drc_json_sha256": hashlib.sha256(b"x").hexdigest()},
                "same": bf.compare(stored, g)}
    index = {"suites": {"dev-v2": {"ok": entry(row(), got()), "bad": entry(row(t3=5), got()),
                                   "err": entry(row(t1=None, t3=None), got())},
                        "dev": {"skip": {"tiers": {}, "recount": {"skip": "no routed board"},
                                         "same": {"status": "no routed board"}}}}}
    c = bf.count(index)
    assert (c["rows"], c["drc_json"], c["same"], c["differs"], c["error row"], c["skipped"]) == (4, 3, 1, 1, 1, 1)
    assert [x["board"] for x in c["listed"]] == ["dev-v2/bad", "dev/skip"]
    assert c["listed"][0]["stored"] == {"T1": 0, "T3": 5} and c["listed"][0]["recount"]["T3"] == 2
