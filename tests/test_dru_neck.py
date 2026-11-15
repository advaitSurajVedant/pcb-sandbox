from router.fr_keepout import dru_neck


def test_widths_last_rule_wins(tmp_path):
    p = tmp_path / "a.kicad_dru"
    p.write_text("(version 1)\n"
                 "(rule \"w\" (condition \"A.NetName == 'A' || A.NetName == 'B'\") (constraint track_width (min 0.5mm)))\n"
                 "(rule \"n\" (condition \"A.NetName == 'A'\") (constraint track_width (min 0.248mm)))\n"
                 "(rule \"x\" (condition \"A.memberOfFootprint('U1')\") (constraint track_width (min 0.1mm)))\n")
    assert dru_neck.widths(p) == {"A": 0.248, "B": 0.5}
