"""pcb-no12: make scripts/gridroute_h.py (copy of router gridroute.py, GRIDX from env, HOLE split into H1..H5) and
scripts/grid_h_board.py (grid_x_board.py pointing at it, rows under runs/builder/grid-v23b/rows). Test-only."""
from pathlib import Path
R = Path(__file__).resolve().parents[1]
s = (R / "router/fr_keepout/gridroute.py").read_text()
s = s.replace("import numpy as np\n", "import os\nimport numpy as np\n", 1)
s = s.replace("GRIDX = set()  #", "GRIDX = set(x for x in os.environ.get('GRIDX', '').split(',') if x)  #", 1)
s = s.replace('    if len(sys.argv) > 10 and sys.argv[10] == "grid-rules":\n        GRIDX.update(("ARC", "HOLE", "MASK"))\n', "", 1)
def rep(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
rep('if "HOLE" in GRIDX or "MASK" in GRIDX:', 'if any(k in GRIDX for k in ("HOLE", "MASK", "H1", "H2", "H3", "H4", "H5")):')
rep('        if "HOLE" in GRIDX:\n            for hx', '        if True:\n            for hx')
rep('''                    for i in range(nl):
                        _stamp(blk[i], cx_, cy_, (hr + hclr + w / 2 + slack) / pitch)''',
'''                    for i in range(nl):
                      if "HOLE" in GRIDX or "H1" in GRIDX:
                        _stamp(blk[i], cx_, cy_, (hr + hclr + w / 2 + slack) / pitch)''')
rep('''                    _stamp(vblk, cx_, cy_, (hr + hclr + via_dr / 2 + slack) / pitch)
                _stamp(vblk, cx_, cy_, (hr + h2h''',
'''                    if "HOLE" in GRIDX or "H2" in GRIDX:
                        _stamp(vblk, cx_, cy_, (hr + hclr + via_dr / 2 + slack) / pitch)
                if "HOLE" in GRIDX or "H3" in GRIDX:
                  _stamp(vblk, cx_, cy_, (hr + h2h''')
rep('''                if isinstance(it, pcbnew.PCB_TRACK) and it.Type() != pcbnew.PCB_VIA_T:
                    s, en = it.GetStart(), it.GetEnd()
                    _capsule(vblk,''', '''                if isinstance(it, pcbnew.PCB_TRACK) and it.Type() != pcbnew.PCB_VIA_T:
                    if not ("HOLE" in GRIDX or "H4" in GRIDX):
                        continue
                    s, en = it.GetStart(), it.GetEnd()
                    _capsule(vblk,''')
rep('''                elif not isinstance(it, pcbnew.PCB_TRACK):
                    bx = it.GetBoundingBox()
                    acc = int(hclr + via_dr / 2 + slack)''', '''                elif not isinstance(it, pcbnew.PCB_TRACK):
                    if not ("HOLE" in GRIDX or "H5" in GRIDX):
                        continue
                    bx = it.GetBoundingBox()
                    acc = int(hclr + via_dr / 2 + slack)''')
(R / "scripts/gridroute_h.py").write_text(s)
b = (R / "scripts/grid_x_board.py").read_text()
b = b.replace('scripts/gridroute_x.py', 'scripts/gridroute_h.py').replace('runs/builder/grid-x"', 'runs/builder/grid-v23b"')
(R / "scripts/grid_h_board.py").write_text(b)
