import glob, os, re, sys
for b in sorted(glob.glob("runs/builder/e358/*/r*")):
    print(b)
    for f in sorted(glob.glob(b + "/**/*", recursive=True)):
        if f.endswith((".dsn", ".ses")) or "stages" in f:
            t = open(f, errors="ignore").read() if f.endswith(".dsn") else ""
            ul = re.findall(r"\(use_layer[^)]*\)", t)
            lay = re.findall(r"\(layer ([^\s)]+)", t)[:2]
            print("  ", os.path.relpath(f, b), os.path.getsize(f), "use_layer", len(ul), sorted(set(ul))[:3], lay)
