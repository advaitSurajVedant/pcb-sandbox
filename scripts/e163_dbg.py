src = open("scripts/e163_check.py").read().split("res = {}")[0]
exec(src)
n = "kitspace_PSLab"
raw = root / "runs/fixtures" / n / "raw.kicad_pcb"
d = g["A"].parse_board(raw)
pl = set()
for v in g["A"]._planes(d).values():
    pl |= set(v)
print(len(pl), list(pl)[:8], d["layers"], len(d["tracks"]))
