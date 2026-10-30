"""E249 dry count: DSN of an E245 arm, limited to nets with opens; Freerouting for a few seconds; print its start count.
uv run python scripts/e249_count.py <dsn> <routed> <input> <workdir>"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.learn.viaspot import scope, stage as S  # noqa: E402

dsn, routed, inp, work = sys.argv[1:5]
work = Path(work)
work.mkdir(parents=True, exist_ok=True)
opens = S.via_opens(routed, inp)
nets = {o["net"] for o in opens}
text, cnt = scope.limit_nets(Path(dsn).read_text(), nets)
(work / "a.dsn").write_text(text)
r = subprocess.run([str(ROOT / "tools/freerouting"), "-de", "a.dsn", "-do", "a.ses", "-mt", "4",
                    "--router.job_timeout=00:00:15", "--router.fanout.enabled=false"],
                   cwd=work, capture_output=True, text=True, timeout=200)
m = re.search(r"for (\d+) unrouted items", r.stdout + r.stderr)
print(json.dumps({"opens": len(opens), "open_nets": len(nets), "scope": cnt, "fr_start_items": int(m.group(1)) if m else None}))
