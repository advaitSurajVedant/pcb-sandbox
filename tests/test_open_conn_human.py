import sys

sys.path.insert(0, ".")
from scripts.open_conn_human import classify, nn, parse_item  # noqa: E402

HUMAN = {
    "nets": {"A", "B", "C", "D"},
    "pads": {("R1", "1"), ("R1", "2"), ("R2", "1"), ("R2", "2"), ("U1", "1"), ("U1", "2")},
    "zones": [("A", ["F.Cu"])],
    "minw": {"B": 0.15, "C": 0.25, "D": 0.25},
    "layers": {"F.Cu"},
    "nzone": 1,
}
W = {"A": 0.25, "B": 0.25, "C": 0.25, "D": 0.25}


def pad(ref, num, net):
    return ("pad", ref, num, net)


def test_parse_item_and_name_normalisation():
    assert parse_item("PTH pad 1 [Net-(D1-Pad1)] of P1 on Back") == ("pad", "P1", "1", "Net-(D1-Pad1)")
    assert parse_item("Track [/~{RESET}] on F.Cu")[3] == "/~RESET"
    assert nn("~{X}") == "~X"


def test_classes_first_match_order():
    assert classify(pad("R1", "1", "Z"), pad("R2", "1", "Z"), HUMAN, None, W) == "NO-REFERENCE"
    assert classify(pad("R9", "1", "A"), pad("R2", "1", "A"), HUMAN, None, W) == "NO-REFERENCE"
    hopen = {"pairs": {frozenset([("R1", "1"), ("R2", "1")])}, "pads": {("R1", "1"), ("R2", "1")}, "nets": {"A"}}
    assert classify(pad("R1", "1", "A"), pad("R2", "1", "A"), HUMAN, hopen, W) == "HUMAN-OPEN"
    assert classify(pad("R1", "2", "A"), pad("R2", "2", "A"), HUMAN, None, W) == "ZONE-NET"
    assert classify(pad("R1", "2", "B"), pad("R2", "2", "B"), HUMAN, None, W) == "NARROWER"
    assert classify(pad("R1", "2", "C"), pad("R2", "2", "C"), HUMAN, None, W) == "SAME-RULES"
    # narrower only when more than 0.001 mm below the router's width
    assert classify(pad("R1", "2", "D"), pad("R2", "2", "D"), HUMAN, None, {"D": 0.2505}) == "SAME-RULES"
