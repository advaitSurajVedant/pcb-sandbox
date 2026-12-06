import re
p="router/e580_launch.py"
s=open(p).read()
s=s.replace('''def run_job(r, k, out):
    from eval import e2e''','''POS = "designer"  # "ours": the picked end-to-end positions of the Referee run (E581)


def run_job(r, k, out):
    from eval import e2e''')
s=s.replace('''    placed = e2e.copy_board(DESIGNER / b / "reference.kicad_pcb", work / "designer" / "placed.kicad_pcb")''','''    src = DESIGNER / b / "reference.kicad_pcb" if POS == "designer" else S / "placed.kicad_pcb"
    placed = e2e.copy_board(src, work / POS / "placed.kicad_pcb")''')
s=s.replace('''    ap.add_argument("--table", action="store_true")
    a = ap.parse_args()
''','''    ap.add_argument("--table", action="store_true")
    ap.add_argument("--positions", default="designer", choices=["designer", "ours"],
                    help="ours = our picked positions of the Referee run (E581), routed alone the same way")
    a = ap.parse_args()
    global POS
    POS = a.positions
''')
open(p,"w").write(s)
