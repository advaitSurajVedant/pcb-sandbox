p = "router/bundle_after.py"
s = open(p).read()
a = s.index('    r = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout"')
b = s.index("    out.with_suffix(\".err\")")
s = s[:a] + '''    r = subprocess.run(["uv", "run", "python", "router/escape/e201_bundles_first.py", "stage-a", str(src), str(out), str(nf), str(secs)],
                       cwd=ROOT, env=env, capture_output=True, text=True, timeout=secs * 3 + 300)
''' + s[b:]
open(p, "w").write(s)
