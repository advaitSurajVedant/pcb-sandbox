"""E204 launcher: designer-via test. 2 boards (PSLab, 120-channel) x 2 arms (oracle = designer's vias on the via-cause nets, random =
same count moved within 5 mm), 1 run each, Router v40 unchanged (same flags/env/time plan as E200/E202: 6 s per connection, board rules,
PCB_E190=1), direct call of router.fr_keepout like E202 (the scorer's prepared input + the offered vias; the Referee's runner has no way
to hand a merged input in).
usage: python router/fr_keepout/e204_launch.py [--pool 4] [--budget S] [--tag t] [--check] [--boards a,b]
--check: builds each merged input and checks it (offered vias, DSN wire types, DRC types vs input) and stops before routing.
Dry smoke: --boards pcbench__kitspace_PSLab --arms oracle --budget 60 --tag dry
Real job: tools/gpu-run e204 uv run python router/fr_keepout/e204_launch.py
Out: runs/builder/e204[/tag]/<board>-<arm>/ ; summary + controls -> runs/builder/e204[/tag]/arms.json (last stdout line)"""
import json
import os
import re
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "router/fr_keepout"))
import e204_vias as V  # noqa: E402

FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
BOARDS = ["pcbench__kitspace_PSLab", "pcbench__kitspace_120-channel-test-board"]
CTRL_RUNS = ["fr-keepout@v40-e14-c1", "fr-keepout@v40-e14-c2"]


def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def sh(cmd, **kw):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, **kw)


def drc(path, out):
    sh([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output", str(out), str(path)], timeout=900)
    try:
        return dict(Counter(v["type"] for v in json.loads(Path(out).read_text())["violations"]))
    except Exception:  # noqa: BLE001
        return None


def check_input(w, res):
    from eval import kicad_py
    dsn = w / "merged.dsn"
    kicad_py.run("export-dsn", w / "input.kicad_pcb", dsn)
    res["dsn_wire_types"] = dict(Counter(re.findall(r"\(type (\w+)\)", dsn.read_text())))
    res["dsn_has_protect_or_fix"] = bool(res["dsn_wire_types"].get("protect") or res["dsn_wire_types"].get("fix"))
    res["drc_input"] = drc(w / "plain_input.kicad_pcb", w / "drc_input.json")
    res["drc_merged"] = drc(w / "input.kicad_pcb", w / "drc_merged.json")
    if res["drc_input"] is not None and res["drc_merged"] is not None:
        res["drc_new_types"] = sorted(set(res["drc_merged"]) - set(res["drc_input"]))


def one(job):
    bid, arm, budget, base, check_only, skip_route, run, nets = job
    w = base / (f"{bid.replace('pcbench__', '')}-{arm}" + (f"-r{run}" if run > 1 else ""))
    res = V.build(bid, arm, w, seed=run - 1, nets=nets)
    res.update(board=bid, arm=arm, nets=nets, run=run, dir=str(w.relative_to(ROOT)), budget_s=int(budget))
    check_input(w, res)
    if check_only:
        return res
    env = dict(os.environ, PCB_STAGES="1", PCB_WITH_RULES="1", PCB_E190="1", E161_OUT="e204")
    with open(w / "log.json", "w") as lo, open(w / "err.log", "w") as er:
        r = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(w / "input.kicad_pcb"), str(w / "routed.kicad_pcb"),
                            str(int(budget)), "0"] + FLAGS, cwd=ROOT, env=env, stdout=lo, stderr=er)
    res["exit"] = r.returncode
    routed = w / "routed.kicad_pcb"
    if not routed.exists():
        res["error"] = "no routed board"
        return res
    designer = ROOT / res["designer"]
    a = sh(["uv", "run", "python", "tools/autopsy.py", "board", str(routed), "--input", str(w / "plain_input.kicad_pcb"),
            "--designer", str(designer), "--json", str(w / "autopsy.json")])
    try:
        au = json.loads((w / "autopsy.json").read_text())
        res["opens"] = au["opens"]
        res["opens_by_cause"] = dict(Counter(o["class"] for o in au["list"]))
        res["vias_total"] = au["vias"]["ours"] if isinstance(au.get("vias"), dict) else au.get("vias")
    except Exception as e:  # noqa: BLE001
        res["autopsy_error"] = repr(e)[:150] + a.stderr[-150:]
    # offered vias still in the routed board: same net, within 0.05 mm of the offered spot
    try:
        import importlib.util
        sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        off = m.parse_board(str(w / "input.kicad_pcb"))
        rb = m.parse_board(str(routed))
        have = {(round(v[0], 1), round(v[1], 1), rb["nets"][v[4]]) for v in rb["vias"]}
        res["offered_kept"] = sum(1 for v in off["vias"] if (round(v[0], 1), round(v[1], 1), off["nets"][v[4]]) in have)
    except Exception as e:  # noqa: BLE001
        res["kept_error"] = repr(e)[:150]
    d = drc(routed, w / "drc.json")
    if d is not None:
        res["drc_errors"], res["shorts"], res["drc_types"] = sum(d.values()), d.get("shorting_items", 0), d
    return res


def controls(bid):
    out = []
    for r in CTRL_RUNS:
        f = ROOT / "runs/autopsy" / r / "dev-v2-rs2" / (bid + ".json")
        if f.exists():
            d = json.loads(f.read_text())
            c = Counter(o["class"] for o in d["list"])
            out.append(dict(run=r, opens=d["opens"], via=c.get("via", 0), wires=c.get("wires", 0), free=c.get("free", 0), walled=c.get("walled", 0)))
    for f in sorted((ROOT / "runs/autopsy").glob("*e191*/dev-v2-rs2/" + bid + ".json")):
        d = json.loads(f.read_text())
        c = Counter(o["class"] for o in d["list"])
        out.append(dict(run=f.parents[1].name, opens=d["opens"], via=c.get("via", 0), wires=c.get("wires", 0)))
    return out


def main():
    pool, tag, check = int(arg("--pool", "4")), arg("--tag", ""), "--check" in sys.argv
    nets, runs = arg("--nets", "via"), int(arg("--runs", "1"))
    boards = arg("--boards", ",".join(BOARDS)).split(",")
    arms = arg("--arms", "oracle,random").split(",")
    base = ROOT / "runs/builder/e204" / tag if tag else ROOT / "runs/builder/e204"
    base.mkdir(parents=True, exist_ok=True)
    from eval import budget
    jobs = []
    for bid in boards:
        req = budget.for_board("dev-v2-rs2", bid)["required"]
        b = float(arg("--budget", str(min(14400.0, max(600.0, 6.0 * req)))))
        jobs += [(bid, a, b, base, check, False, r, nets) for r in range(1, runs + 1) for a in arms]
    with ThreadPoolExecutor(pool) as ex:
        runs = list(ex.map(one, jobs))
    summ = dict(check_only=check, runs=runs, controls={b: controls(b) for b in boards},
                go="GO if on both boards oracle via-cause opens >=30% below the lowest control run, below random arm, and opens/shorts/errors not above the highest control")
    (base / "arms.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps({"runs": [{k: r.get(k) for k in ("board", "arm", "run", "via_nets", "offered", "dsn_wire_types", "drc_new_types", "opens", "opens_by_cause", "offered_kept", "shorts", "drc_errors", "error")} for r in runs]}))


if __name__ == "__main__":
    main()
