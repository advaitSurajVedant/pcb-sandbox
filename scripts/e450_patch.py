"""One-off: rewrite the E428 stage-1 block of router/fr_keepout/__main__.py to run in passes (E450 flag)."""
p = "/home/advait/pcb-sandbox/router/fr_keepout/__main__.py"
s = open(p).read()
a = s.index('            if keep and jt1 >= 15:\n                dsn1, ses1 = work / "stage1.dsn"')
b = s.index("    if REGIONS and not ses1_text:")
new = '''            if keep and jt1 >= 15:
                dsn1, ses1 = work / "stage1.dsn", work / "stage1.ses"
                passes = [(keep, None)]
                big = None
                if os.environ.get("PCB_E450") == "1":  # E450 (default off): each block's in-block nets on ONE signal layer, alternating F.Cu/B.Cu by block order; the other layer is a board-wide keepout in that pass
                    order = sorted(set(bf["net_block"].values()))
                    lay = {b_: ("F.Cu", "B.Cu")[i % 2] for i, b_ in enumerate(order)}
                    passes = []
                    for L in ("F.Cu", "B.Cu"):
                        g = {n for n in keep if lay.get(bf["net_block"].get(n)) == L}
                        if g:
                            passes.append((g, "B.Cu" if L == "F.Cu" else "F.Cu"))
                    bx = list(bf["box"].values())
                    big = (min(v[0] for v in bx) - 30, min(v[1] for v in bx) - 30, max(v[2] for v in bx) + 30, max(v[3] for v in bx) + 30)
                    info["block_first"]["e450_passes"] = [(len(g), o) for g, o in passes]
                wiring_all, text_cur = [], text
                share_p = share1 / max(1, len(passes))
                for pi, (g, other) in enumerate(passes):
                    tt = text_cur
                    if other:
                        tt = keepout.patch_dsn(tt, [{"layer": other, "box": big}])
                    dsn1.write_text(staged.only_nets(tt, g))
                    if ses1.exists():
                        ses1.unlink()
                    cmd1 = [str(base.FREEROUTING), "-de", str(dsn1), "-do", str(ses1), "-mt", str(base.THREADS),
                            f"--router.job_timeout={base._hms(max(5, int(jt1 * share_p)))}"]
                    if NO_FANOUT:
                        cmd1.append("--router.fanout.enabled=false")
                    t1 = time.monotonic()
                    lg1 = work / ("freerouting-stage1.log" if len(passes) == 1 else f"freerouting-stage1-{pi}.log")
                    with open(lg1, "w") as log:
                        try:
                            subprocess.run(cmd1, stdout=log, stderr=subprocess.STDOUT, timeout=left1 * share_p, cwd=work)
                        except subprocess.TimeoutExpired:
                            info["block_first"]["stage1_killed"] = True
                    info["block_first"]["stage1_s"] = round(info["block_first"].get("stage1_s", 0) + time.monotonic() - t1, 1)
                    sc1 = base._SCORE.findall(lg1.read_text(errors="replace"))
                    if sc1:
                        info["block_first"]["stage1_unrouted"] = info["block_first"].get("stage1_unrouted", 0) + int(sc1[-1][1])
                    if ses1.exists() and ses1.stat().st_size > 0:
                        w = staged.fixed_wiring(ses1.read_text(), to_dsn=True, tokens=tok)
                        wiring_all.append(w)
                        text_cur = staged.with_wiring(text_cur, w)  # a later pass sees it as fixed copper
                if wiring_all:
                    wiring = blockfirst.route_wiring("\\n".join(wiring_all))
                    info["block_first"]["wires_kept"] = len(wiring.splitlines())
                    text = staged.with_wiring(text, wiring)   # normal wires: ses1_text stays empty, so no merge_ses
'''
open(p, "w").write(s[:a] + new + s[b:])
