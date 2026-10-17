p = "router/fr_keepout/__main__.py"
s = open(p).read()
s = s.replace('''BUNDLE_FIRST = False  # pcb-foii''', '''STAGED = False  # pcb-foii: `--fr-staged` routes the nets of predicted bundles alone first (a third of the time), fixed for the rest
BUNDLE_FIRST = False  # pcb-foii''', 1)
s = s.replace('''    dsn.write_text(text)
    info["minima"] = minima''', '''    ses1_text = ""
    if STAGED:
        from router.fr_keepout import bundles, staged
        data = bundles.compute_sub(inp)
        keep = staged.bundle_nets((data or {}).get("bundles", []))
        info["staged"] = {"bundle_nets": len(keep)}
        left1, jt1 = base.plan(budget_s, time.monotonic() - t0)
        if keep and jt1 >= 15:
            dsn1, ses1 = work / "stage1.dsn", work / "stage1.ses"
            dsn1.write_text(staged.only_nets(text, keep))
            cmd1 = [str(base.FREEROUTING), "-de", str(dsn1), "-do", str(ses1), "-mt", str(base.THREADS),
                    f"--router.job_timeout={base._hms(int(jt1 / 3))}"]
            if NO_FANOUT:
                cmd1.append("--router.fanout.enabled=false")
            with open(work / "freerouting-stage1.log", "w") as log:
                try:
                    subprocess.run(cmd1, stdout=log, stderr=subprocess.STDOUT, timeout=left1 / 3, cwd=work)
                except subprocess.TimeoutExpired:
                    info["staged"]["stage1_killed"] = True
            sc1 = base._SCORE.findall((work / "freerouting-stage1.log").read_text(errors="replace"))
            if sc1:
                info["staged"]["stage1_unrouted"] = int(sc1[-1][1])
            if ses1.exists() and ses1.stat().st_size > 0:
                ses1_text = ses1.read_text()
                wiring = staged.fixed_wiring(ses1_text)
                info["staged"]["fixed_items"] = len(wiring.splitlines())
                text = staged.with_wiring(text, wiring)
    dsn.write_text(text)
    info["minima"] = minima''', 1)
s = s.replace('''        scores = base._SCORE.findall((work / "freerouting.log").read_text(errors="replace"))
        if scores:
            info["fr_final"]''', '''        if ses1_text and ses.exists() and ses.stat().st_size > 0:
            from router.fr_keepout import staged
            ses.write_text(staged.merge_ses(ses.read_text(), ses1_text))
        scores = base._SCORE.findall((work / "freerouting.log").read_text(errors="replace"))
        if scores:
            info["fr_final"]''', 1)
s = s.replace('''    if "--fr-bundle-first" in a:''', '''    if "--fr-staged" in a:
        a.remove("--fr-staged")
        STAGED = True
    if "--fr-bundle-first" in a:''', 1)
open(p, "w").write(s)
