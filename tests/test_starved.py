import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from router.fr_keepout import legalize as L  # noqa: E402


def test_layer_names():
    assert L._cu_layer("B.Cu") == "B.Cu"
    assert L._cu_layer("bottom_copper") == "B.Cu"
    assert L._cu_layer("top_copper") == "F.Cu"
    assert L._cu_layer("weird") is None


def test_dist_segment():
    assert abs(L._dist((0, 1), (-1, 0), (1, 0)) - 1) < 1e-9
    assert abs(L._dist((3, 0), (-1, 0), (1, 0)) - 2) < 1e-9


def test_starved_pads():
    rep = {"violations": [{"type": "starved_thermal",
                           "description": "x (layer B.Cu; zone min spoke count 2; actual 1)",
                           "items": [{"description": "Zone [GND]", "pos": {"x": 1, "y": 2}},
                                     {"description": "PTH pad 60 [GND] of U2", "pos": {"x": 3, "y": 4}}]}]}
    assert L.starved_pads(rep) == [(3, 4, "B.Cu")]


SES = """(session b
  (routes
    (resolution um 10)
    (network_out
      (net GND
        (wire
          (path F.Cu 2500
            10000 -20000
            30000 -20000
          )
        )
        (wire
          (path B.Cu 2500
            10000 -20000
            30000 -20000
          )
        )
        (via "Via[0-1]_800:400_um" 20000 -20000)
        (wire
          (path F.Cu 2500
            500000 -500000
            600000 -500000
          )
        )
      )
    )
  )
)
"""


def test_filter_ses_layer_and_via():
    # pad at (2, 2) mm on F.Cu: drops F.Cu wire passing it and the via; keeps B.Cu wire and the far wire
    txt, n = L.filter_ses(SES, [(2.0, 2.0, "F.Cu")], 1.0)
    assert n == 2
    assert txt.count("(wire") == 2 and "(via" not in txt
    assert "B.Cu" in txt and "500000" in txt


def test_filter_ses_none():
    txt, n = L.filter_ses(SES, [(40.0, 40.0, None)], 1.0)
    assert n == 0 and txt == SES


def test_filter_ses_dsn_layer_names():
    txt = SES.replace("F.Cu", "top_copper").replace("B.Cu", "bottom_copper")
    out, n = L.filter_ses(txt, [(2.0, 2.0, "F.Cu")], 1.0)
    assert n == 2 and "bottom_copper" in out
