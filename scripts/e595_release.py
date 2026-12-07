"""E595: write runs/e595/plan.json from plan_merged.json: route=True only on layouts that passed the pre-route gate
(zero_gap==0 and p0 and shorts==0, minus the 7 named no-vote layouts); record sha256 of each placed file.
usage: python3 scripts/e595_release.py [--verify]"""
import hashlib, json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]
O = R / "runs/e595"
EXCL = {("clock_cb2", "PIN-DES", "state0"), ("clock_cb2", "PIN-DES", "spread0"), ("clock_cb2", "PIN-DES", "ch0.7"),
        ("VariableGainAmplifier", "PIN-OURS", "spread0"), ("VariableGainAmplifier", "PIN-DES", "state0"),
        ("VariableGainAmplifier", "PIN-DES", "spread0"), ("VariableGainAmplifier", "PIN-DES", "ch0.7")}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    if "--verify" in sys.argv:
        plan = json.load(open(O / "plan.json"))
        bad = [(x["board"], x["arm"], x["setting"]) for x in plan["layouts"]
               if x.get("route") and sha(R / x["dir"] / "placed.kicad_pcb") != x["sha256"]]
        print(json.dumps({"mismatch": bad}))
        return
    plan = json.load(open(O / "plan_merged.json"))
    gate = {(g["board"], g["arm"], g["setting"]): g for g in json.load(open(O / "preroute_gate.json"))}
    n = 0
    for x in plan["layouts"]:
        k = (x["board"], x["arm"], x["setting"])
        g = gate[k]
        x["route"] = bool(x["p0"] and g["p0"] and g["shorts"] == 0 and g["zero_gap"] == 0 and k not in EXCL)
        x["sha256"] = sha(R / x["dir"] / "placed.kicad_pcb")
        n += x["route"]
    (O / "plan.json").write_text(json.dumps(plan, indent=1))
    per = {}
    for x in plan["layouts"]:
        if x["route"]:
            per[x["board"]] = per.get(x["board"], 0) + 1
    print(json.dumps({"routed": n, "per_board": per}))


main()
