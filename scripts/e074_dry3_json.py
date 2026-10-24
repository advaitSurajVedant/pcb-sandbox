import json
d = json.load(open("runs/builder/e074/dry5.json"))
rows = []
for r in d["rows"]:
    rows.append(dict(board=r["board"], planned=r["conns"], closed_by_laid_copper=r["core"], share=round(r["core"] / r["conns"], 2),
                     wires_laid=r["laid"], unlaid_no_fit=r["obo"]["one_by_one_why"]["no_fit"], shorts=r["shorts"],
                     clearance=r["clearance"], other_errors_same_as_input=r["errors"], seconds=r["seconds"]))
gate = rows[0]["share"] >= .3 and rows[1]["share"] >= .3 and rows[2]["closed_by_laid_copper"] >= 10 and all(
    x["shorts"] == 0 and x["clearance"] == 0 and x["seconds"] <= 120 for x in rows)
json.dump(dict(rows=rows, gate_passed=gate, fix=["pads of the connection's own net are no obstacle (same-net copper)",
     "clearance at the pads of parts the board's rule file loosens (fine pitch REF: 0.1 mm) is that rule's, not 0.3 mm"],
     cause="same-net pads (stacked pads of one pin, 0.2-0.4 mm apart) blocked every start point; the 0.3 mm clearance beside fine-pitch pads came second"),
    open("runs/builder/e074/dry3.json", "w"), indent=1)
print(gate, [x["share"] for x in rows])
