"""pcb-x0cy item 3: which stored file of fr-work has the same copper as keep/pre_fallback.kicad_pcb?
usage: fb_prefile_match.py [dir with keep/ and fr-work/]  (default pcb-r6xi rx1, rx2)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parents[1]
import re
import hashlib

UU = re.compile(r"\(uuid [^)]*\)|\(tstamp [^)]*\)")


def norm_sha(p):
    ls = [UU.sub("", x).strip() for x in Path(p).read_text().splitlines()]
    keys = ("(segment", "(via", "(start", "(end", "(width", "(layer", "(net", "(size", "(drill", "(at")
    ls = [x for x in ls if x.startswith(keys)]
    return hashlib.sha256("\n".join(sorted(ls)).encode()).hexdigest()[:12], len(ls)


dirs = [Path(a) for a in sys.argv[1:]] or [ROOT / "runs/builder/route-repeat" / x for x in ("rx1", "rx2")]
for d in dirs:
    print(d.name, "pre_fallback", norm_sha(d / "keep/pre_fallback.kicad_pcb"), "pre_cleanup", norm_sha(d / "keep/pre_cleanup.kicad_pcb"))
    for f in sorted((d / "fr-work").glob("*.kicad_pcb")) + [d / "out.kicad_pcb", d / "in.kicad_pcb"]:
        print("  ", f.name, norm_sha(f))
