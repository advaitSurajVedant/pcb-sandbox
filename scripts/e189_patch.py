p="router/fr_keepout/e182_both.py"
s=open(p).read()
s=s.replace('''def _start(name, w, inp, b, seed, flags):
    w.mkdir(parents=True, exist_ok=True)
    for f in inp.parent.iterdir():  # the board, its project/rules files and the designer lists travel with it
        if f.name.startswith(inp.stem + "."):
            shutil.copyfile(f, w / ("input." + f.name.split(".", 1)[1]))
''','''RULE_FILES = ("designer.json", "rules.json", "required.json", "layout.json")


def suite_dir(out: Path):
    """E189: the board's suite folder runs/suites/<suite>/<board>/ (holds the designer list and rule files the run
    folder lacks). From env PCB_SUITE_BOARD_DIR, else from the output path .../runs/eval/<run>/<suite>/<board>/s<k>/
    (the repo root = the dir above that 'runs'), else None."""
    e = os.environ.get("PCB_SUITE_BOARD_DIR")
    if e:
        return Path(e)
    ps = list(out.resolve().parents)
    for i, d in enumerate(ps):
        if d.name == "eval" and d.parent.name == "runs" and i >= 3:
            board, suite = ps[i - 2], ps[i - 3 + 1] if False else ps[i - 3]
            return d.parent / "suites" / suite.name / board.name
    return None


def _start(name, w, inp, b, seed, flags, sdir=None):
    w.mkdir(parents=True, exist_ok=True)
    for f in inp.parent.iterdir():  # the board, its project/rules files and the designer lists travel with it
        if f.name.startswith(inp.stem + "."):
            shutil.copyfile(f, w / ("input." + f.name.split(".", 1)[1]))
    if sdir is not None:  # rule files the run folder lacks come from the board's own suite folder
        for suf in RULE_FILES:
            if not (w / ("input." + suf)).exists() and (sdir / ("input." + suf)).is_file():
                shutil.copyfile(sdir / ("input." + suf), w / ("input." + suf))
''')
s=s.replace('''    procs = {n: _start(n, work / n, inp, b, seed, flags) for n in ARMS}''','''    sdir = suite_dir(out)
    procs = {n: _start(n, work / n, inp, b, seed, flags, sdir) for n in ARMS}''')
open(p,"w").write(s)
