"""Print the compact view of runs/builder/static-vs-routed/summary.json and control.json (pcb-spy, informational)."""
import json

D = "runs/builder/static-vs-routed/"
s = json.load(open(D + "summary.json"))
print("procedure", json.dumps(s["procedure"]))
print("missing", s["missing"])
r2 = lambda v: None if v is None else round(v, 2)  # noqa: E731
for r, o in s["within_run"].items():
    print(r, "rows", o["rows"], "T2<1", o["rows_T2_lt_1"], o.get("note", ""))
    if o["rows_T2_lt_1"] >= 1:
        for c, v in o.items():
            if c.endswith("_ratio"):
                print("   %-16s n=%d auc=%s rho=%s" % (c, v["n"], r2(v["auc_T2lt1"]), r2(v["spearman_lost"])))
print("same-procedure groups", s["same_procedure_groups"])
print("pairs rudy_peak", s["within_board_pairs"]["rudy_peak_ratio"])
for t in s["top5_loss_v2"]:
    print(t)
c = json.load(open(D + "control.json"))
print(json.dumps(c)[:900])
