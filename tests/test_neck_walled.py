from pathlib import Path

from eval import sexpr
from router.fr_keepout import neck_walled as nw

R = Path.home() / "pcb-data/pcbench"
EXG = R / "OpenHardwareExG_Shield_OpenHardwareExG_Shield"
PWM = R / "pwm-2420-lus_pwm-2420-lus"


class P:
    def __init__(self, x, y, w, h, angle=0.0):
        self.x, self.y, self.w, self.h, self.angle = x, y, w, h, angle

    def centre(self):
        return self.x, self.y


def test_free_width_fine_pitch_row():
    # 0.25 x 1.52 pads (long axis along x) at 0.5 mm pitch, clearance 0.2032: 2 * (0.375 - 0.2032)
    p, q = P(0, 0, 1.52, 0.25), P(0, 0.5, 1.52, 0.25)
    assert abs(nw.free_width(p, [q], 0.2032) - 0.3436) < 1e-6


def test_free_width_open_pad_is_unbounded():
    p = P(0, 0, 1.0, 0.5)
    assert nw.free_width(p, [P(5, 0, 1.0, 0.5)], 0.2) == float("inf")   # same row end to end, not beside


def test_off_changes_nothing_when_no_wall():
    text = "(resolution um 10)\n(network\n)"
    assert nw.apply(text, [], 0.0)[0] == text


def test_dsn_neck_on_real_boards():
    if not (EXG / "unrouted.dsn").exists() or not PWM.exists():
        return
    for d, nets, narrow in ((EXG, {"AGND", "/AVDD", "/AVDD1", "+3.3VADC"}, 0.254), (PWM, {"GND"}, 0.25)):
        text = (d / "unrouted.dsn").read_text()
        new, info = nw.apply(text, sexpr.parse_file(d / "unrouted.kicad_pcb"), 0.0)
        assert nets <= set(info["nets"])
        assert info["narrow_mm"] == narrow
        assert "_e231" in new and new != text
