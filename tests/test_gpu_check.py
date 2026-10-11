import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from router.learn import gpu_check as g  # noqa: E402


def test_choose_two_devices_picks_discrete():
    devs = [{"index": 0, "name": "iGPU", "total_memory": 512 << 20},
            {"index": 1, "name": "RX", "total_memory": 8 << 30}]
    idx, why = g.choose_device(devs)
    assert idx == 1 and "discrete" in why


def test_choose_none_and_one():
    assert g.choose_device([])[0] is None
    assert g.choose_device([{"index": 0, "name": "x", "total_memory": 1}])[0] == 0


def test_override_for():
    assert g.override_for("gfx1031") == "10.3.0"
    assert g.override_for("gfx1102:sramecc-") == "11.0.0"
    assert g.override_for("gfx942") is None


def test_write_record(tmp_path):
    rec = g.build_record({"torch": "x"}, False, [], None, "none", {}, {}, {}, {"devices": "e"})
    p = tmp_path / "o" / "gpu-check.json"
    g.write_record(rec, str(p))
    d = json.loads(p.read_text())
    for k in ("versions", "available", "devices", "device_used", "env_set_by_script",
              "timings", "agreement", "errors"):
        assert k in d
