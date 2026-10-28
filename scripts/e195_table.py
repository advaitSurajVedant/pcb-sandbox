import glob, json
rows = [json.load(open(p)) for p in sorted(glob.glob("runs/builder/e195/*/row.json"))]
al = {
    "start": "07:37:21",
    "v40_arm": "routed.kicad_pcb last written 09:54:13 (8232 s); log.json empty = never finished",
    "plan_arm": "routed 10:17:10, log.json 10:20:27 = 9786 s, over its arm budget 8644 s",
    "note": "plan finished ~1140 s late, leaving ~126 s to score two huge boards; run cut at ~9912 s; no output board",
}
json.dump({"rows": rows, "aleste": al}, open("runs/builder/e195/table.json", "w"), indent=1)
print(len(rows))
