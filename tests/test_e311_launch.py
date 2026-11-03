import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router.e311_launch import run  # noqa: E402


def test_timeout_kills_group(tmp_path):
    st, secs = run(["sh", "-c", "sleep 30 & sleep 30"], tmp_path / "l.log", 1)
    assert st == "timeout" and secs < 10
    time.sleep(0.2)
    import subprocess
    assert subprocess.run(["pgrep", "-f", "sleep 30"], capture_output=True).stdout == b""


def test_ok(tmp_path):
    assert run(["true"], tmp_path / "l.log", 5)[0] == "ok"
