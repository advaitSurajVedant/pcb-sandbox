p="router/fr_keepout/__main__.py"
s=open(p).read()
s=s.replace('''    t0 = time.monotonic()
    if pour.ENABLED:  # pcb-s3wl (v38): opt-in power pour after the stub cleanup, in its own reserve
        info = _route_main(inp, out, budget_s - pour.RESERVE_S, seed, t0)
        return _pour(info, inp, out, t0, budget_s)
    return _route_main(inp, out, budget_s, seed, t0)
''','''    t0 = time.monotonic()
    if pour.ENABLED:  # pcb-s3wl (v38): opt-in power pour after the stub cleanup, in its own reserve
        info = _route_main(inp, out, budget_s - pour.RESERVE_S, seed, t0)
        _via2(info, inp, out, t0, budget_s - pour.RESERVE_S, seed)
        return _pour(info, inp, out, t0, budget_s)
    info = _route_main(inp, out, budget_s, seed, t0)
    _via2(info, inp, out, t0, budget_s, seed)
    return info


VIA2_COST = 0  # pcb-cjgt (tidy-small-v1): `--via-price-second N` = a second full pass with Freerouting's via cost N, small boards only
VIA2_MAX_PADS = 120
VIA2_MIN_S = 150.0  # the second pass needs at least this much of the budget left, else it is skipped


def _count_vias(path) -> int:
    return len(re.findall(r"\\(via\\b", Path(path).read_text(errors="replace")))


def _via2(info: dict, inp, out, t0: float, budget_s: float, seed: int) -> None:
    """Small boards v37 already ends clean (the router's own DRC score (0,0,0)): rerun with a via price, keep the
    new route only if it is also clean and has fewer vias. Any other board: one 'skipped' line, nothing else."""
    if not VIA2_COST:
        return
    v: dict = {}
    info["via2"] = v
    try:
        out = Path(out)
        pads = regions.pad_dump(inp)["pads"]
        v["pads"] = pads
        rules = out.resolve().parent / "fr-work" / "input.kicad_pcb"
        if pads > VIA2_MAX_PADS:
            v["skipped"] = "pads>%d" % VIA2_MAX_PADS
        elif not out.exists():
            v["skipped"] = "no route"
        else:
            work = out.resolve().parent / "fr-work"
            base_sc = reroute._score(out, rules, work)
            v["first"] = list(base_sc)
            left = budget_s - (time.monotonic() - t0) - 5.0
            if base_sc != (0, 0, 0):
                v["skipped"] = "first pass not clean"
            elif left < VIA2_MIN_S:
                v["skipped"] = "time"
            else:
                t1 = time.monotonic()
                v2 = out.resolve().parent / "via2"
                v2.mkdir(exist_ok=True)
                o2 = v2 / out.name
                reroute.EXTRA_FR_ARGS.append(f"--router.scoring.via_costs={int(VIA2_COST)}")
                try:
                    _route_main(inp, o2, left, seed, t1)
                except SystemExit:
                    v["skipped"] = "second pass wrote no session"
                if o2.exists():
                    sc2 = reroute._score(o2, v2 / "fr-work" / "input.kicad_pcb", v2 / "fr-work")
                    n1, n2 = _count_vias(out), _count_vias(o2)
                    v.update(second=list(sc2), vias_first=n1, vias_second=n2)
                    if sc2 == (0, 0, 0) and n2 < n1:
                        out.write_text(o2.read_text())
                        v["kept"] = "second"
                    else:
                        v["kept"] = "first"
                v["s"] = round(time.monotonic() - t1, 1)
    except Exception as e:  # optional pass: never lose the routed board to it
        v["error"] = f"{type(e).__name__}: {str(e)[:150]}"
    print("via-price-second: %s" % json.dumps(v), file=sys.stderr, flush=True)
    info["total_s"] = round(time.monotonic() - t0, 2)
''')
s=s.replace('''    if "--fr-via-cost" in a:''','''    if "--via-price-second" in a:  # pcb-cjgt (tidy-small-v1)
        i = a.index("--via-price-second")
        global VIA2_COST
        VIA2_COST = int(a[i + 1])
        del a[i:i + 2]
    if "--fr-via-cost" in a:''')
open(p,"w").write(s)
