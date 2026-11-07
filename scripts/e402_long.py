"""E402 s2: long-cap Freerouting run on the raw export of one board; prints misread connection lines. usage: e402_long.py <short>"""
import re, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import window_clip as W  # noqa
b = Path("runs/builder/e402") / sys.argv[1] / "bis"
d = b / "11-raw-long"
d.mkdir(exist_ok=True)
shutil.copyfile(b / "00-raw-pcbnew" / "c.dsn", d / "c.dsn")
print(W.fr(d / "c.dsn", d, 110)[1])
log = (d / "fr.log").read_text()
lines = [l for l in log.splitlines() if re.search(r"U\d+-\d+|-\d+ ->|unrouted", l, re.I)]
(d / "misread.txt").write_text("\n".join(lines))
for l in lines[-8:]:
    print(l[-160:])
