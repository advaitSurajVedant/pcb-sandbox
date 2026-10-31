"""E256 helpers: designer boards with user-named copper layers (Front/Back/Top/Bottom) read as zero copper by
tools/autopsy.parse_board; write a copy with F.Cu/B.Cu names and parse that."""
import re
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "runs/builder/e256/norm"
MAP = {"Front": "F.Cu", "Back": "B.Cu", "Top": "F.Cu", "Bottom": "B.Cu"}


def norm_path(src):
    src = Path(src)
    t = src.read_text(errors="replace")
    m = re.search(r"\(layers\s*\(0 (\S+) signal\)", t)
    if not m or m.group(1) == "F.Cu":
        return src
    for k, v in MAP.items():
        t = re.sub(r'(?<=[\s("])%s(?=[\s)"])' % k, v, t)
    OUT.mkdir(parents=True, exist_ok=True)
    dst = OUT / (src.parent.name + "_" + src.name)
    dst.write_text(t)
    return dst
