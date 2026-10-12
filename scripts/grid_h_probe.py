"""pcb-no12: make scripts/gridroute_hp.py = gridroute_h.py with a print of which track adds cells to vblk through H4."""
from pathlib import Path

R = Path(__file__).resolve().parents[1]
s = (R / "scripts/gridroute_h.py").read_text()
a = "                    _capsule(vblk, s.x, s.y, en.x, en.y, ox, oy, pitch, it.GetWidth() / 2 + hclr + via_dr / 2 + slack)\n"
assert s.count(a) == 1
b = ("                    _pre = vblk.copy()\n" + a +
     "                    _new = int((vblk & ~_pre).sum())\n"
     "                    if _new:\n"
     "                        print('H4NEW', _new, it.GetLayerName(), s.x/1e6, s.y/1e6, en.x/1e6, en.y/1e6, it.GetWidth()/1e6, 'net', it.GetNetname(),"
     " 'c', c/1e6, 'hclr', hclr/1e6, 'viad', via_d/1e6, 'viadr', via_dr/1e6, 'layers', len(layers), file=sys.stderr)\n")
(R / "scripts/gridroute_hp.py").write_text(s.replace(a, b))
