"""one-off: tidy build_exg of e584_build.py"""
p = "scripts/e584_build.py"
L = open(p).read().split("\n")
a = next(i for i, l in enumerate(L) if l.startswith("    ours = pose(("))
b = next(i for i, l in enumerate(L) if "assert abs((cur[2] - rot)" in l)
new = [
    '    ours = pose((S.parent / "placed.kicad_pcb").read_text(), "U1")',
    "    x, y, rot, uuid = ours",
    '    if which == "des":',
    '        x, y, rot, _ = pose((Path("data/boards/placement") / EXG / "reference.kicad_pcb").read_text(), "U1")',
    '    cur = pose(inp_text, "U1")',
    '    inp_text, _ = set_at(inp_text, "U1", x, y, (rot - cur[2]) % 360)  # pad angles follow the part rotation',
]
L[a:b + 1] = new
open(p, "w").write("\n".join(L))
