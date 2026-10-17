import re
p="router/search/place_search.py"
s=open(p).read()
s=s.replace('''

def better(a, b)''','''
# v6 (pcb-rk4p): opt-in `--trial-router v34`: trial routes use Router v34 (the pin since pcb-it1r); default stays v21
SWITCHES_V34 = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup",
                "--grid-legal"]
INNER_ROUTER_V34 = {
    "name": "fr-keepout v34", "commit": "3d4a87c3", "eval_commit": "ab2f80c", "budget_s": 300.0, "seed": 0,
    "command": [*INNER_ROUTER["command"], *SWITCHES_V34],
}
TRIAL_ROUTERS = {"v21": INNER_ROUTER, "v34": INNER_ROUTER_V34}


def better(a, b)''',1)
s=s.replace("def route_value(placed: Path, work: Path, limit_s: float, deadline: float, router_fn=None, value_fn=None) -> dict:",
"def route_value(placed: Path, work: Path, limit_s: float, deadline: float, router_fn=None, value_fn=None,\n                inner=None) -> dict:")
s=s.replace('''    if router_fn is None:
        fill = {"input": str(placed), "output": str(routed), "budget_s": f"{INNER_ROUTER['budget_s']:g}",
                "seed": str(INNER_ROUTER["seed"])}
        cmd = [str(a).format(**fill) for a in INNER_ROUTER["command"]]
        st, s = _run(cmd, ROOT, min(limit_s, INNER_ROUTER["budget_s"]), work / "router.log")''','''    if router_fn is None:
        inner = inner or INNER_ROUTER
        fill = {"input": str(placed), "output": str(routed), "budget_s": f"{inner['budget_s']:g}",
                "seed": str(inner["seed"])}
        cmd = [str(a).format(**fill) for a in inner["command"]]
        st, s = _run(cmd, ROOT, min(limit_s, inner["budget_s"]), work / "router.log")''')
s=s.replace("v4: bool = False, wide: bool = False) -> dict:","v4: bool = False, wide: bool = False,\n           trial_router: str = \"v21\") -> dict:")
s=s.replace("end, router_fn, value_fn)","end, router_fn, value_fn,\n                        TRIAL_ROUTERS[trial_router])")
s=s.replace('''    ap.add_argument("--v4",''','''    ap.add_argument("--trial-router", choices=sorted(TRIAL_ROUTERS), default="v21",
                    help="v6: router for the trial routes (default v21 = the old pin)")
    ap.add_argument("--v4",''')
s=s.replace("wide=a.wide)","wide=a.wide, trial_router=a.trial_router)")
open(p,"w").write(s)
