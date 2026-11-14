"""E535 forced-stop test on a small board: stop Freerouting after pass N, check the session written.
usage: e535_stop_test.py <fr-work dir with board.dsn> <out dir> <stop_after_pass>"""
import json
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, ".")
from eval.baselines import freerouting as base  # noqa: E402
from router.fr_keepout import yield_stop as Y  # noqa: E402

src, out, n = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), int(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
shutil.copyfile(src / "board.dsn", out / "board.dsn")
ses = out / "board.ses"
ses.unlink(missing_ok=True)
Y.should_stop = lambda u, e, b, k, h=0.5: len(u) >= n
cmd = [str(base.FREEROUTING), "-de", str(out / "board.dsn"), "-do", str(ses), "-mt", "1", "--router.job_timeout=00:10:00"]
t = time.monotonic()
info = Y.run(cmd, out / "freerouting.log", 600, 100, t, 1, cwd=out)
info.update(ses_exists=ses.exists(), ses_bytes=ses.stat().st_size if ses.exists() else 0, s=round(time.monotonic() - t, 1))
print(json.dumps(info))
