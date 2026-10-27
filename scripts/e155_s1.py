import json
f = json.load(open("runs/builder/e155/facts.json"))
thr = 16.0
plan = sorted(k for k, v in f.items() if v["area_per_conn"] <= thr)
must_plan = ["kitspace_PSLab", "kitspace_120-channel-test-board"]
must_v40 = ["karabas-nano_karabas-nano-revB", "Aleste-520EX_aleste", "OpenHardwareExG_Shield_OpenHardwar"]
others = [p for p in plan if p not in must_plan]
ok = all(m in plan for m in must_plan) and not any(m in plan for m in must_v40) and len(others) <= 5
# first fact in the pre-ruled order: layers, connections, then area per connection
cnt_conn = sorted(k for k, v in f.items() if v["conn"] <= 339)
res = dict(
    rule="area_per_conn <= 16.0 mm2 (board bbox area / sum(pads-1 per net)), from the input board only",
    accepted=ok, threshold=thr, boards_sent_to_plan=plan, others_beyond_the_two=others,
    layers_fact="fails: PSLab 4, 120ch 2; ExG 4, karabas/Aleste 2",
    connections_fact="fails: PSLab 339, 120ch 249 vs ExG 382, karabas 613, Aleste 1616; any cut sending both low sends %d boards" % len(cnt_conn),
    margin="fragile: 120ch 15.5 vs karabas 16.5; threshold must lie in [15.5,16.5)",
    order_test_share="not used (autopsy bundles need a routed board)",
    psl_recount="runs/builder/e155/psl_recount.json: plan arm under the Referee rules: 0 clearance, 0 shorts, 8 courtyard (input's own); under arm-input rules 519 clearance",
    facts=f)
json.dump(res, open("runs/builder/e155/s1.json", "w"), indent=1)
print(ok, len(plan), plan, len(cnt_conn))
