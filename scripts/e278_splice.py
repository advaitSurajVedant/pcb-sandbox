"""one-off: replace lines 288-325 of lane_ribbon_lay.py by scripts/e278_blk.txt"""
from pathlib import Path
R = Path(__file__).resolve().parents[1]
p = R / "router/fr_keepout/lane_ribbon_lay.py"
L = p.read_text().split("\n")
blk = (R / "scripts/e278_blk.txt").read_text().rstrip("\n").split("\n")
assert L[287].strip().startswith("path = lay = None") and "rec.update(laid=True" in L[325]
L = L[:287] + blk + L[325:]
s = "\n".join(L).replace("start_mm=round(ts, 1)", "start_mm=0")
p.write_text(s)
(R / "scripts/e278_blk.txt").unlink()
