"""E182 read + pick. Poured boards scored under the board's own rules; keep by (shorts, rule errors, opens), ties keep v40.
usage: uv run python scripts/e182_read.py --tag e182 [--boards a,b]          (dirs runs/e143/<tag>-e180off|e181p/pcbench__<board>)
       uv run python scripts/e182_read.py --pairs     (test on the 4 saved pairs, no routing)
Per board: runs/e143/<tag>-pick/<id>/{routed.kicad_pcb,pick.json}; summary runs/builder/e182/read_<tag>.json.
pick.json: kept route, both routes' opens by cause, shorts, rule errors, Freerouting end vs alone, wall vs e14 budget."""
import json, os, shutil, sys
os.chdir("/home/advait/pcb-sandbox")
sys.path.insert(0, "."); sys.path.insert(0, "tools")
from eval import metrics, budget
import autopsy as A

ALONE = {"plan": "runs/builder/e181/read_e181-e181p.json", "v40": "runs/builder/e181/read_e180-e180off.json"}
BOARDS = ["kitspace_120-channel-test-board", "kitspace_PSLab", "74Logic_SA_ADC_SA-ADC", "wavegen_waveform-generator"]
SAVED_V40 = {"kitspace_120-channel-test-board": "runs/e143/e180-e180off", "kitspace_PSLab": "runs/e143/e180-e180off",
             "74Logic_SA_ADC_SA-ADC": "runs/builder/e176", "wavegen_waveform-generator": "runs/builder/e176"}
BAD = 10 ** 9


def score(d, label):
    """d: board dir with routed.kicad_pcb (+ input files / rules-in). Returns the numbers of one route."""
    v = {}
    r = d + "/routed.kicad_pcb"
    if not os.path.exists(r):
        return dict(error="no routed.kicad_pcb", shorts=BAD, rule_n=BAD, open=BAD)
    w = "runs/builder/e182/work/%s/%s" % (label, os.path.basename(d.rstrip("/")))
    os.makedirs(w, exist_ok=True)
    sf = "runs/structure-freeze/dev-v2-rs2/" + os.path.basename(d.rstrip("/"))
    src = d + "/rules-in" if os.path.isdir(d + "/rules-in") else d if os.path.exists(d + "/input.designer.json") else sf
    for f in os.listdir(src):
        if f.startswith("input."):
            shutil.copy(os.path.join(src, f), os.path.join(w, f))
            if not f.endswith(".kicad_pcb"):
                shutil.copy(os.path.join(src, f), os.path.join(w, "routed." + f.split("input.", 1)[1]))
    if os.path.exists(d + "/input.kicad_pcb"):
        shutil.copy(d + "/input.kicad_pcb", w + "/input.kicad_pcb")
    shutil.copy(r, w + "/routed.kicad_pcb")
    try:
        lg = json.load(open(d + "/log.json"))
        v["fr_end_s"] = lg.get("fallback_start_s"); v["budget_s"] = lg.get("budget_s"); v["total_s"] = lg.get("total_s")
    except Exception:
        pass
    try:
        o = metrics.tiers(w + "/input.kicad_pcb", w + "/routed.kicad_pcb", runtime_s=None)
        v["shorts"] = o["T1_shorts"]
        errs = o.get("detail", {}).get("error_types") or {}
        v["rule_errs"] = errs
        v["rule_n"] = sum(n for k, n in errs.items() if k != "solder_mask_bridge") if isinstance(errs, dict) else o["T3_drc_errors"]
        a = A.autopsy(w + "/routed.kicad_pcb", w + "/input.kicad_pcb", crossings_budget=0.1)
        v["open"] = a["opens"]; v["causes"] = a["classes"]
    except Exception as e:
        v.update(error=str(e)[:150], shorts=BAD, rule_n=BAD, open=BAD)
    return v


def key(v):
    return tuple(BAD if v.get(k) is None else v[k] for k in ("shorts", "rule_n", "open"))


def pick(v40, plan):
    """Legal first: fewer shorts, then fewer rule errors (mask bridges excluded: the input's own), then fewer opens; ties keep v40."""
    return "plan" if key(plan) < key(v40) else "v40"


def alone(kind, short):
    try:
        for k, v in json.load(open(ALONE[kind])).items():
            if k.endswith(short):
                return v.get("fr_end_s")
    except Exception:
        return None


def decide(short, v40d, pland, outd, label):
    a, b = score(v40d, label + "/v40"), score(pland, label + "/plan")
    kept = pick(a, b)
    e14 = budget.for_board("dev-v2-rs2", "pcbench__" + short)
    e14 = min(14400.0, max(600.0, 6.0 * e14["required"]))
    res = dict(board=short, kept=kept, v40=a, plan=b, e14_budget_s=e14,
               fr_end_alone=dict(v40=alone("v40", short), plan=alone("plan", short)),
               wall_s=max(a.get("total_s") or 0, b.get("total_s") or 0))
    if outd:
        os.makedirs(outd, exist_ok=True)
        shutil.copy((v40d if kept == "v40" else pland) + "/routed.kicad_pcb", outd + "/routed.kicad_pcb")
        json.dump(res, open(outd + "/pick.json", "w"), indent=1, default=str)
    return res


def show(res):
    f = lambda v: "%s/%s/%s" % (v["shorts"], v["rule_n"], v["open"])
    print("%-24s kept=%-4s v40 s/r/o=%s plan=%s" % (res["board"][:24], res["kept"], f(res["v40"]), f(res["plan"])), flush=True)


if __name__ == "__main__":
    out = {}
    if "--pairs" in sys.argv:
        tag = "pairs"
        for s in BOARDS:
            bid = "pcbench__" + s
            res = decide(s, SAVED_V40[s] + "/" + bid, "runs/e143/e181-e181p/" + bid, None, "pairs")
            out[s] = res; show(res)
    else:
        tag = sys.argv[sys.argv.index("--tag") + 1]
        bs = sys.argv[sys.argv.index("--boards") + 1].split(",") if "--boards" in sys.argv else BOARDS
        for s in bs:
            bid = "pcbench__" + s
            res = decide(s, "runs/e143/%s-e180off/%s" % (tag, bid), "runs/e143/%s-e181p/%s" % (tag, bid),
                         "runs/e143/%s-pick/%s" % (tag, bid), tag)
            out[s] = res; show(res)
    os.makedirs("runs/builder/e182", exist_ok=True)
    json.dump(out, open("runs/builder/e182/read_%s.json" % tag, "w"), indent=1, default=str)
