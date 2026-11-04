from pathlib import Path
p = Path("scripts/e346_split.py")
s = p.read_text()
s = s.replace('wd = OUT / "lay/work" / n / "R"', 'wd = OUT / "lay/work" / n / ARM', 1)
s = s.replace('OUT = ROOT / "runs/builder/e346"\n', 'OUT = ROOT / "runs/builder/e346"\nimport os\nARM = os.environ.get("E346_ARM", "R")\nSUF = "" if ARM == "R" else "_" + ARM\n', 1)
s = s.replace('OUT / "table.txt"', 'OUT / ("table%s.txt" % SUF)').replace('OUT / "rows.jsonl").write_text', 'OUT / ("rows%s.jsonl" % SUF)).write_text')
p.write_text(s)
