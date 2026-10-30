import collections, json, subprocess, sys
for f in sys.argv[1:]:
    subprocess.run(["tools/kicad-cli", "pcb", "drc", "--format", "json", "--severity-error", "--output", "/tmp/claude-1000/_d.json", f], capture_output=True)
    d = json.load(open("/tmp/claude-1000/_d.json"))
    print(f, dict(collections.Counter(v["type"] for v in d["violations"])))
    for v in d["violations"]:
        if v["type"] == "shorting_items":
            print("  ", v["description"][:140], [i["description"][:50] for i in v["items"]]); break
