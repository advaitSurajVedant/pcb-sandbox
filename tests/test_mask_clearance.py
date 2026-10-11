"""fr-keepout v22 (pcb-djlh): --mask-clearance raises DSN clearances to mask margin + 0.01 mm on strict boards only."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from router.fr_keepout import keepout  # noqa: E402

DSN = """(structure
    (rule
      (width 200)
      (clearance 200)
      (clearance 200 (type default_smd))
    )
)"""
MINIMA = {"min_track_width": 0.1, "min_clearance": 0.0}


def run(text, mask_mm, on=True):
    """What route() does to the clamped DSN text when the switch is on or off."""
    text = keepout.clamp_dsn(text, MINIMA)
    if not on:
        return text
    f = keepout.mask_clearance_floor(text, mask_mm)
    if f:
        text = keepout.clamp_dsn(text, {**MINIMA, "min_clearance": max(MINIMA["min_clearance"], f)})
    return text


def test_off_is_v21():
    assert run(DSN, 0.25, on=False) == keepout.clamp_dsn(DSN, MINIMA) == DSN


def test_strict_raises_every_clearance():
    out = run(DSN, 0.25)
    assert keepout.smallest_untyped_clearance(out) == 0.26
    assert "(clearance 260 (type default_smd))" in out


def test_equal_and_below_identical_to_off():
    for m in (0.2, 0.2004, 0.15, 0.0):
        assert run(DSN, m) == run(DSN, m, on=False)


def test_pad_to_mask(tmp_path):
    p = tmp_path / "a.kicad_pcb"
    p.write_text("(kicad_pcb (setup (pad_to_mask_clearance 0.2) (x 1)))")
    assert keepout.pad_to_mask_mm(p) == 0.2
    p.write_text("(kicad_pcb (setup))")
    assert keepout.pad_to_mask_mm(p) == 0.0
    assert keepout.pad_to_mask_mm(tmp_path / "none") == 0.0
