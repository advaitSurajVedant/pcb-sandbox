import json
d = json.load(open("runs/builder/e182/stages.json"))
for s in d:
    s["label"] = s["label"]
d.insert(0, dict(id="split", label="Start two routes side by side", kind="plan",
    does="Copy the board and its rule files into two work folders and start Router v40 (arm v40) and the via-free plan (arm plan) at once, each with the board's whole budget minus a 3% scoring reserve (30-120 s), Freerouting threads 1 each.",
    params=dict(arms="v40, plan", arm_budget="budget_s - reserve", reserve_frac=0.03, freerouting_threads=1,
                env_v40="PCB_WITH_RULES=1", env_plan="PCB_WITH_RULES=1 PCB_E181_PLAN_ONLY=1",
                entry="router.fr_keepout.e182_both (2 Freerouting processes per board: the scorer's pool must leave a core for each)")))
d.append(dict(id="pick", label="Keep the legal-first better poured board", kind="check",
    does="Score both poured boards under the board's own rules and keep the one with fewer shorts, then fewer rule errors (mask bridges excluded), then fewer open connections; ties keep v40.",
    params=dict(key="shorts, rule errors, opens", ties="v40")))
json.dump(d, open("runs/builder/e182/stages2.json", "w"), indent=1)
