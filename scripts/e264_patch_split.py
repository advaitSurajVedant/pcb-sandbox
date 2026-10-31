"""one-off: derive scripts/e264_split.py from e261_split.py (no metrics; tag is a dir under runs/builder/e264)"""
s = open("scripts/e261_split.py").read()
s = s.replace('ROOT / "runs/builder/e261" / tag', 'ROOT / "runs/builder/e264" / tag')
s = s.replace('"E261"', '"E264"')
i = s.index("    # metrics")
j = s.index('    (d / "report.json")')
s = s[:i] + s[j:]
open("scripts/e264_split.py", "w").write(s)
