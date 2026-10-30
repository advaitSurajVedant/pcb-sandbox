p = "router/bundle_after.py"
s = open(p).read()
s = s.replace("""                       cwd=ROOT, env=env, capture_output=True, text=True, timeout=secs * 3 + 300)
    return""", """                       cwd=ROOT, env=env, capture_output=True, text=True, timeout=secs * 3 + 300)
    out.with_suffix(".err").write_text((r.stdout or "")[-1500:] + (r.stderr or "")[-3000:])
    return""")
open(p, "w").write(s)
