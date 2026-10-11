import csv
rows = [r for r in csv.DictReader(open("runs/builder/pool-v2-cands/table.tsv"), delimiter="\t")
        if r["rule_B"] == "yes" and r["rule_A"] == "no" and r["kept_B"] == "yes"]
for r in rows:
    print(r["board"], r["connections"], r["ref_p0"], r["placement_items"], r["placement_types"], r["split_source"])
