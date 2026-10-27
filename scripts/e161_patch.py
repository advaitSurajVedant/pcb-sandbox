p='router/fr_keepout/e161.py'
s=open(p).read()
s=s.replace('''def score(board, rules_from) -> tuple:''','''RULES_ROOT = Path(__file__).resolve().parents[2] / "runs/structure-freeze/dev-v2-rs2"


def rules_board(inp, out) -> Path:
    """The board whose .kicad_pro/.kicad_dru are the rules: the input if it has a project file beside it, else the Referee's
    rules dir copy of the board named like the run dir (E152's counting error: no project file = KiCad's 0.2 mm default)."""
    inp = Path(inp)
    if inp.with_suffix(".kicad_pro").is_file():
        return inp
    cand = RULES_ROOT / Path(out).resolve().parent.name / "input.kicad_pcb"
    return cand if cand.is_file() else inp


def score(board, rules_from) -> tuple:''')
s=s.replace('''        sv = score(out, inp)
    except''','''        rules = rules_board(inp, out)
        rec["rules_from"] = str(rules)
        sv = score(out, rules)
    except''')
s=s.replace("sp = score(pout, inp)","sp = score(pout, rules)")
open(p,'w').write(s)
