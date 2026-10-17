p = 'router/fr_keepout/__main__.py'
s = open(p).read()
a = '    dsn.write_text(text)\n    info["minima"] = minima'
assert a in s
s = s.replace(a, '''    if BUNDLE_FIRST:  # pcb-foii: nets of predicted bundles first in the DSN network section
        from router.fr_keepout import bundles, netorder
        data = bundles.compute_sub(inp)
        info["bundle_first"] = {"bundles": len((data or {}).get("bundles", []))}
        if data:
            text, info["bundle_first"]["nets_moved"] = netorder.reorder(text, data["bundles"])
''' + a, 1)
b = 'STITCH = True  # v16'
assert b in s
s = s.replace(b, 'BUNDLE_FIRST = False  # pcb-foii: `--fr-bundle-first` puts the nets of predicted bundles first in the DSN\n' + b, 1)
c = '    if "--grid-legal" in a:'
assert c in s
s = s.replace(c, '''    if "--fr-bundle-first" in a:
        a.remove("--fr-bundle-first")
        BUNDLE_FIRST = True
''' + c, 1)
open(p, 'w').write(s)
