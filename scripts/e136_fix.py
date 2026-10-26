p="router/fr_keepout/__main__.py"
s=open(p).read()
s=s.replace("    from router.fr_keepout import plan_input\n    work = Path(out)","    work = Path(out)",1)
s=s.replace("    req = plan_input.required_path(Path(inp).resolve().parent.name)\n    root = Path(__file__).resolve().parents[2]\n",
"""    root = Path(__file__).resolve().parents[2]
    req = None
    for suite in ("dev-v2-rs", "place-v2-rs"):
        q = root / "eval/suites/rs" / suite / Path(inp).resolve().parent.name / "input.required.json"
        if q.exists():
            req = q
            break
""",1)
open(p,"w").write(s)
