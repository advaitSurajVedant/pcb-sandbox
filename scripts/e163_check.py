"""E163 step 1: E145 one-layer call vs what our plan laid (E157 runs s0..s15). Informational.
Per board: model call per net (e145 logistic), plan outcome per net = fully connected, copper on one layer, no via.
Seed 0 additionally 'legal' = no DRC error whose text names the net. Weighted by connections (pads-1) too.
Out: runs/builder/e163/s1.json"""
import importlib.util, json, math, sys, collections
from pathlib import Path
import numpy as np
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root)); sys.path.insert(0, str(root / "scripts"))
import os; os.chdir(root)
from eval import drc, metrics
sp = importlib.util.spec_from_file_location("ap", root / "tools/autopsy.py"); AP = importlib.util.module_from_spec(sp); sp.loader.exec_module(AP)
src = open("scripts/e145_table.py").read().split("def bal(")[0]
g = {"__name__": "e145_fns", "__file__": str(root / "scripts/e145_table.py")}
src = src.replace("or nm not in lay", "").replace("lay[nm]", "lay.get(nm, set())").replace("via.get(nm)", "via.get(nm, 0)")
exec(compile(src, "e145_table_fns", "exec"), g)
M = json.load(open("runs/builder/e145/model_logistic.json"))
mu, sd, w = map(np.array, (M["mu"], M["sd"], M["w"]))
tdef = open("scripts/e145_train.py").read(); ns = {"math": math}
exec(tdef[tdef.index("def fx"):tdef.index("X = np.array")], ns)
sig = lambda z: 1 / (1 + math.exp(-z))
BOARDS = ["OpenHardwareExG_Shield_OpenHardwareExG_Shield", "kitspace_PSLab",
          "karabas-nano_karabas-nano-revB", "P8000_WDC_Emulator_P8000_WDC_Emulator"]
OUT = root / "runs/builder/e163"; OUT.mkdir(parents=True, exist_ok=True)


def outcome(plan):
    """net name -> (laid_one_layer bool) for nets with copper; also set of open nets."""
    b = AP.parse_board(plan)
    opens = {b["nets"][o[4]] if isinstance(o[4], int) and o[4] < len(b["nets"]) else None for o in AP.ratsnest(b, max_pads=5000)}
    lay, via = collections.defaultdict(set), collections.Counter()
    for t in b["tracks"]:
        if t[6]:
            lay[b["nets"][t[6]]].add(t[5])
    for v in b["vias"]:
        via[b["nets"][v[4]]] += 1
    return {n: (len(ls) == 1 and not via[n] and n not in opens) for n, ls in lay.items()}, opens


res = {}
for name in BOARDS:
    g["part"][name] = "eval"
    rows = g["board_rows"](name)
    call = {r["net"]: sig(float((np.array(ns["fx"](r), dtype=np.float64) - mu) / sd @ w + M["b"])) > 0.5 for r in rows}
    ncon = {r["net"]: max(r["pads"] - 1, 1) for r in rows}
    base = root / "runs/builder/e157" / name
    outs = []
    for s in range(16):
        p = base / f"s{s}" / "plan.kicad_pcb"
        outs.append(outcome(p)[0] if p.exists() else None)
    done16 = [o for o in outs if o]
    # seed-0 legality: nets named in DRC errors
    bad = set()
    try:
        r = drc.run(base / "s0/plan.kicad_pcb", rules_from=base / "s0/input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
        for v in r["report"].get("violations") or []:
            if metrics._is_error(v):
                txt = json.dumps(v)
                for n in call:
                    if n in txt:
                        bad.add(n)
    except Exception as e:  # noqa
        bad = None
    t = {"yes_yes": 0, "yes_no": 0, "no_yes": 0, "no_no": 0}; tw = dict(t); tl = dict(t)
    k16 = collections.Counter()
    for n, c in call.items():
        laid = bool(outs[0] and outs[0].get(n))
        laid_legal = laid and (bad is not None and n not in bad)
        k = ("yes" if c else "no") + "_" + ("yes" if laid else "no")
        t[k] += 1; tw[k] += ncon[n]
        kl = ("yes" if c else "no") + "_" + ("yes" if laid_legal else "no"); tl[kl] += 1
        k16[sum(1 for o in done16 if o.get(n))] += 0
    tot = sum(t.values()); totw = sum(tw.values())
    dis = (t["yes_no"] + t["no_yes"]) / tot; disw = (tw["yes_no"] + tw["no_yes"]) / totw
    disl = (tl["yes_no"] + tl["no_yes"]) / tot
    # of the 16: mean fraction of orders in which model-yes / model-no nets were laid
    def mean_laid(want):
        v = [sum(1 for o in done16 if o.get(n)) / max(len(done16), 1) for n, c in call.items() if c == want]
        return round(sum(v) / max(len(v), 1), 3)
    res[name] = {"nets": tot, "table_nets": t, "table_conns": tw, "table_nets_legal_seed0": tl,
                 "disagree_nets": round(dis, 3), "disagree_conns": round(disw, 3), "disagree_nets_legal": round(disl, 3),
                 "runs_ok": len(done16), "mean_orders_laid_if_model_yes": mean_laid(True), "mean_orders_laid_if_model_no": mean_laid(False),
                 "drc_bad_nets_seed0": None if bad is None else len(bad)}
    # wires-blame (PSLab, karabas): autopsy of seed-0 plan, blockers' nets the model called yes
    if name in (BOARDS[1], BOARDS[2]):
        a = AP.autopsy(base / "s0/plan.kicad_pcb", base / "s0/input.kicad_pcb")
        wl = [x for x in a["list"] if x["class"] == "wires"]
        cnt = sum(1 for x in wl if any(call.get(bn) for bn in x["blockers"]))
        cntlaid = sum(1 for x in wl if any(outs[0] and outs[0].get(bn) for bn in x["blockers"]))
        res[name]["wires_opens"] = len(wl); res[name]["wires_blamed_on_model_yes"] = cnt
        res[name]["wires_blamed_on_plan_laid_one_layer"] = cntlaid
    print(name[:20], json.dumps({k: res[name][k] for k in ("nets", "table_nets", "disagree_nets", "disagree_conns", "disagree_nets_legal")}))
go = sum(1 for v in res.values() if v["disagree_nets"] >= 0.25)
res["_verdict"] = {"boards_ge_25pct": go, "go": go >= 2}
(OUT / "s1.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res["_verdict"]))
