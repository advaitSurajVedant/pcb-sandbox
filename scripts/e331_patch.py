p = "router/e331_job.py"
s = open(p).read()
s = s.replace('ap.add_argument("--no-e329", action="store_true")',
 'ap.add_argument("--no-e329", action="store_true")\n'
 'ap.add_argument("--pass-on", action="store_true", help="set PCB_E190=1 instead of popping it")\n'
 'ap.add_argument("--full-only", help="PSLab:default,100,25;120ch:default,12,25 -> only these cells, full budget x 2 reps, runs/builder/e331/pass/")')
s = s.replace('    env.pop("PCB_E190", None)\n',
 '    if args.pass_on:\n        env["PCB_E190"] = "1"\n    else:\n        env.pop("PCB_E190", None)\n')
s = s.replace('e329 = None\nif not args.no_e329:',
'''if args.full_only:
    full = {b: e14(BOARDS[b]) for b in BOARDS}
    ft = []
    for part in args.full_only.split(";"):
        b, cs = part.split(":")
        ft += [dict(tag="pass", board=b, cost=c, rep=r, budget_s=full[b]) for c in cs.split(",") for r in (1, 2)]
    with ThreadPoolExecutor(args.j) as ex:
        fres = list(ex.map(one, ft))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "pass.json").write_text(json.dumps(fres, indent=1))
    print("done", flush=True)
    sys.exit(0)

e329 = None
if not args.no_e329:''')
open(p, "w").write(s)
