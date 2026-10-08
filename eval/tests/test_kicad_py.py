"""eval/kicad_py 'refill': refills zones with pcbnew's ZONE_FILLER and changes nothing else integrity checks."""
import shutil
from pathlib import Path

import pytest

from eval import integrity, kicad_py, sexpr
from eval.suites import build

FIX = Path(__file__).parent / "fixtures"
BOARD = FIX / "ecc83-pp.kicad_pcb"
COPPER = ("segment", "arc", "via")


def reference(tmp_path: Path) -> Path:
    """The KiCad-normalized fixture with its tracks and fills (a suite reference); raw demos differ on resave."""
    build.make_case(BOARD, tmp_path / "case")
    return tmp_path / "case" / "reference.kicad_pcb"


def copy_board(src: Path, dst_dir: Path, mutate=None) -> Path:
    dst_dir.mkdir()
    dst = dst_dir / src.name
    if mutate is None:
        shutil.copyfile(src, dst)
    else:
        tree = sexpr.parse_file(src)
        mutate(tree)
        dst.write_text(sexpr.dump(tree) + "\n")
    shutil.copyfile(src.with_suffix(".kicad_pro"), dst.with_suffix(".kicad_pro"))
    return dst


def items(tree, heads) -> list[str]:
    return sorted(sexpr.dump(c) for c in tree if sexpr.head(c) in heads)


def fills(tree) -> int:
    return sum(len(sexpr.children(z, "filled_polygon")) for z in sexpr.children(tree, "zone"))


def test_refill_changes_nothing_but_fills(tmp_path):
    ref = reference(tmp_path)
    src = copy_board(ref, tmp_path / "src")
    dst = tmp_path / "out" / ref.name
    dst.parent.mkdir()
    r = kicad_py.run("refill", src, dst)
    a, b = sexpr.parse_file(ref), sexpr.parse_file(dst)
    n_zones = len(sexpr.children(a, "zone"))
    assert n_zones >= 1 and r == {"ok": True, "zones_filled": n_zones}
    assert fills(b) >= 1
    assert items(a, COPPER) == items(b, COPPER) and items(a, COPPER)
    assert items(a, ("footprint",)) == items(b, ("footprint",))
    c = integrity.compare(ref, dst)
    assert c["ok"], c["diffs"][:3]


def shift_first_fill(tree, dx: float = 100.0):
    z = sexpr.children(tree, "zone")[0]
    pts = sexpr.find(sexpr.children(z, "filled_polygon")[0], "pts")
    for xy in sexpr.children(pts, "xy"):
        xy[1] = f"{float(xy[1]) + dx:g}"


def test_refill_repairs_a_stale_fill(tmp_path):
    ref = reference(tmp_path)
    stale = copy_board(ref, tmp_path / "stale", mutate=shift_first_fill)
    c = integrity.compare(ref, stale)
    assert not c["ok"] and {d["section"] for d in c["diffs"]} == {"zone_fill"}
    assert any("extends outside the zone outline" in d["what"] for d in c["diffs"])
    dst = tmp_path / "out" / ref.name
    dst.parent.mkdir()
    r = kicad_py.run("refill", stale, dst)
    assert r["zones_filled"] == len(sexpr.children(sexpr.parse_file(ref), "zone"))
    c = integrity.compare(ref, dst)
    assert c["ok"], c["diffs"][:3]
    assert fills(sexpr.parse_file(dst)) >= 1


def test_refill_fails_closed_on_a_missing_board(tmp_path):
    with pytest.raises(kicad_py.KicadPyError, match="refill"):
        kicad_py.run("refill", tmp_path / "nope.kicad_pcb", tmp_path / "out.kicad_pcb")
    assert not (tmp_path / "out.kicad_pcb").exists()
