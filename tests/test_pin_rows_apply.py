"""pcb-qfkv part A: the row pass (apply_rows) and its opt-in switch in joint search. Needs KiCad's python (subprocess)."""
import json
import shutil
import subprocess
from pathlib import Path

from router.place import pin_rows as pr
from router.search import place_search as ps

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "tests/data/pin_rows"

HELPER = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
import pcbnew
from router.place import pin_rows as pr
src, strip, out, fixed = sys.argv[2:6]
fixed = None if fixed == "None" else fixed
if strip == "strip":   # keep only the chips and the parts of the groups: a free board to test the geometry
    b = pcbnew.LoadBoard(src)
    keep = set()
    for g in pr.find_groups(pr._load(b)):
        keep.add(g["chip"]); keep.update(g["parts"])
    for fp in list(b.GetFootprints()):
        if fp.GetReference() not in keep:
            b.Remove(fp)
    src = out.replace("o.kicad_pcb", "stripped.kicad_pcb")
    b.Save(src)
    del b
    fixed = None
res = pr.apply_rows(src, out, fixed)
b0 = pr._load(pcbnew.LoadBoard(src)); b1 = pr._load(pcbnew.LoadBoard(out))
gs = pr.find_groups(b0)
res["before"] = sum(pr.in_row(g, b0) for g in gs); res["after"] = sum(pr.in_row(g, b1) for g in gs)
print(json.dumps(res))
'''


def _run(tmp_path, strip):
    out = tmp_path / "o.kicad_pcb"
    for ext in (".kicad_pro", ".kicad_dru"):
        shutil.copyfile(DATA / ("driverino_input" + ext), out.with_suffix(ext))
    p =subprocess.run(["/usr/bin/python3", "-c", HELPER, str(ROOT), str(DATA / "driverino_placed.kicad_pcb"),
                        "strip" if strip else "keep", str(out), str(DATA / "driverino_fixed.json")],
                       capture_output=True, text=True, timeout=120)
    lines = [x for x in p.stdout.splitlines() if x.startswith("{")]
    assert lines, p.stderr[-600:]
    return json.loads(lines[-1]), out


def test_rows_on_free_board(tmp_path):   # ThinkerShield's own layout has room: groups are rowed, in pin order, quickly
    out = tmp_path / "o.kicad_pcb"
    shutil.copyfile(DATA / "thinker_ref.kicad_pro", out.with_suffix(".kicad_pro"))
    p = subprocess.run(["/usr/bin/python3", "-c", HELPER, str(ROOT), str(DATA / "thinker_ref.kicad_pcb"),
                        "keep", str(out), "None"], capture_output=True, text=True, timeout=120)
    lines = [x for x in p.stdout.splitlines() if x.startswith("{")]
    assert lines, p.stderr[-600:]
    res = json.loads(lines[-1])
    assert res["groups"] >= 1 and res["rowed"] >= 1
    assert res["rowed"] + res["skipped"] == res["groups"]
    assert res["after"] > res["before"] and res["seconds"] < 10


def test_crowded_board_skips_and_stays_legal(tmp_path):   # Driverino's placement is packed: groups are left as placed
    res, out = _run(tmp_path, False)
    assert res["rowed"] + res["skipped"] == res["groups"] and res["seconds"] < 10
    assert ps.p0_ok(DATA / "driverino_input.kicad_pcb", out, DATA / "driverino_fixed.json")


def test_search_without_switch_never_calls_apply_rows(tmp_path, monkeypatch):
    def boom(*a, **k):
        raise AssertionError("apply_rows_sub called")
    monkeypatch.setattr(pr, "apply_rows_sub", boom)
    inp = tmp_path / "in.kicad_pcb"
    inp.write_text("in")
    fx = tmp_path / "fixed.json"
    fx.write_text("{}")

    def place_fn(i, f, o, sp, lg, lim=300.0, extra=()):
        o.write_text("p%s%s" % (sp, extra))
        return True
    log = ps.search(inp, fx, tmp_path / "o" / "out.kicad_pcb", 400, tmp_path / "w",
                    lambda placed, routed, limit: (routed.write_text("r"), ("ok", 1.0))[1],
                    lambda routed, placed, deadline: (0, 0, 0), place_fn, p0_fn=lambda p: True)
    assert "pin_rows" not in log


def test_search_with_switch_logs_and_keeps_p0(tmp_path, monkeypatch):
    calls = []

    def fake(p, tmp, fixed, timeout=60.0):
        calls.append(p.name)
        tmp.write_text("rowed")
        return {"groups": 1, "rowed": 1, "skipped": 0, "seconds": 0.1}
    monkeypatch.setattr(pr, "apply_rows_sub", fake)
    inp = tmp_path / "in.kicad_pcb"
    inp.write_text("in")
    fx = tmp_path / "fixed.json"
    fx.write_text("{}")

    def place_fn(i, f, o, sp, lg, lim=300.0, extra=()):
        o.write_text("p%s" % sp)
        return True
    log = ps.search(inp, fx, tmp_path / "o" / "out.kicad_pcb", 400, tmp_path / "w",
                    lambda placed, routed, limit: (routed.write_text("r"), ("ok", 1.0))[1],
                    lambda routed, placed, deadline: (0, 0, 0), place_fn, p0_fn=lambda p: True, pin_rows=True)
    assert calls and log["pin_rows"][ps.STATE0[0]]["rowed"] == 1
    assert (tmp_path / "o" / "out.kicad_pcb").read_text() == "rowed"
    # P0 fails on the rowed file -> the unrowed placement is kept
    calls.clear()
    log = ps.search(inp, fx, tmp_path / "o2" / "out.kicad_pcb", 400, tmp_path / "w2",
                    lambda placed, routed, limit: (routed.write_text("r"), ("ok", 1.0))[1],
                    lambda routed, placed, deadline: (0, 0, 0), place_fn,
                    p0_fn=lambda p: p.name != "rowed.kicad_pcb", pin_rows=True)
    assert (tmp_path / "o2" / "out.kicad_pcb").read_text() != "rowed"
    assert "P0" in log["pin_rows"][ps.STATE0[0]]["kept"]
