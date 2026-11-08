import sys, json, re, pathlib
d = pathlib.Path(sys.argv[1])
for l in (d/"trace.jsonl").read_text().splitlines():
    r = json.loads(l)
    t = (d/r["file"]).read_text()
    print(r["file"], round(r["t_s"]), "vias", len(re.findall(r"^\s*\(via\b", t, re.M)), "segs", len(re.findall(r"^\s*\(segment\b", t, re.M)))
