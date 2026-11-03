p = "router/fr_keepout/__main__.py"
t = open(p).read()
a = '    if os.environ.get("E201_NETS_FILE"):'
assert t.count(a) == 1
t = t.replace(a, '''    if os.environ.get("E322_TRUNKS"):  # E322 s3 (default off): per-wire trunk copper goes in the DSN as fixed wire, back on the board after import
        from router.fr_keepout import trunk_fix
        text, info["trunks"] = trunk_fix.apply(text, json.loads(Path(os.environ["E322_TRUNKS"]).read_text()))
''' + a)
b = '        info["output"] = "routed"\n        snaps.snap(out, "import")'
assert t.count(b) == 1
t = t.replace(b, '''        if os.environ.get("E322_TRUNKS"):
            _r = subprocess.run([ribbon.PY, "-m", "router.fr_keepout.trunk_fix", "merge", str(out), os.environ["E322_TRUNKS"]],
                                capture_output=True, text=True, timeout=120)
            info["trunks_merged"] = _r.stdout.strip()[-80:]
''' + b)
open(p, "w").write(t)
