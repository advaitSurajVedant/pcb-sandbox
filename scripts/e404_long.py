"""E404: 100 s Freerouting on the saved c.dsn of each variant (k0) so the end-of-run unrouted list is printed.
usage: e404_long.py <short>  -> runs/builder/e404/<short>/<v>/long/fr.log"""
import shutil, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import window_clip as W  # noqa

root = Path("runs/builder/e404") / sys.argv[1]


def one(v):
    d = root / v / "long"
    d.mkdir(exist_ok=True)
    shutil.copyfile(root / v / "k0" / "c.dsn", d / "c.dsn")
    W.fr(d / "c.dsn", d, 100)
    return v


with ThreadPoolExecutor(3) as ex:
    print(list(ex.map(one, ("des", "raw", "snap"))))
