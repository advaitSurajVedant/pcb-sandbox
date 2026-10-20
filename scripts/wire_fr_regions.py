"""One-off: wire --fr-regions into router/fr_keepout/__main__.py (pcb-nq02)."""
p = "router/fr_keepout/__main__.py"
s = open(p).read()
s = s.replace("BUNDLE_FIRST = False  # pcb-foii",
              "REGIONS = False  # pcb-nq02: `--fr-regions` routes 4 regions in parallel Freerouting processes first (boards over 250 pads only)\nBUNDLE_FIRST = False  # pcb-foii", 1)
s = s.replace('''    dsn.write_text(text)
    info["minima"] = minima''', '''    if REGIONS and not ses1_text:
        from router.fr_keepout import regions, staged
        pd = regions.pad_dump(inp)
        if pd["pads"] <= regions.MIN_PADS:
            info["regions"] = {"skipped": "pads<=250"}
        else:
            sp = regions.split(pd["nets"])
            ses1_text, info["regions"] = regions.run(
                text, sp, work, regions.CAP_FRACTION * budget_s - (time.monotonic() - t0), NO_FANOUT)
            if ses1_text:
                wiring = staged.fixed_wiring(ses1_text)
                info["regions"]["fixed_items"] = len(wiring.splitlines())
                text = staged.with_wiring(text, wiring)
    dsn.write_text(text)
    info["minima"] = minima''', 1)
s = s.replace('''    if "--fr-bundle-first" in a:''', '''    if "--fr-regions" in a:
        a.remove("--fr-regions")
        REGIONS = True
    if "--fr-bundle-first" in a:''', 1)
open(p, "w").write(s)
