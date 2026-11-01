from pathlib import Path
p = Path("router/fr_keepout/__main__.py")
t = p.read_text()
a = '''            snaps.snap(out, "legalize")
            nothing = (info.get("fr_final", {}).get("unrouted", 1) == 0 and not info["legalize"]["deleted"]
                       and not st["deleted"] and not spots)
            if REROUTE and nothing:
                info["reroute"] = {"skipped": "nothing to reroute"}
            elif REROUTE and e105.skip_reroute(budget_s):'''
b = '''            snaps.snap(out, "legalize")
            rolled = False
            if os.environ.get("E298_ROLLBACK") == "1" and rb_info and rb_info.get("applied") and (work / "lanes.json").exists():
                from router.fr_keepout import lane_rollback  # E298 (default off): lanes not joined pad to pad go; their nets re-route
                shutil.copyfile(out, work / "pre_rollback.kicad_pcb")
                info["rollback"] = lane_rollback.run(out, work)
                rolled = bool(info["rollback"].get("rolled_n"))
                snaps.snap(out, "rollback")
            nothing = (info.get("fr_final", {}).get("unrouted", 1) == 0 and not info["legalize"]["deleted"]
                       and not st["deleted"] and not spots and not rolled)
            if REROUTE and nothing:
                info["reroute"] = {"skipped": "nothing to reroute"}
            elif REROUTE and e105.skip_reroute(budget_s) and not rolled:'''
assert a in t
t = t.replace(a, b)
a2 = '''            snaps.snap(out, "reroute")
            if budget_s - (time.monotonic() - t0) >= STUB_MIN_S:'''
b2 = '''            if rolled and (work / "pre_rollback.kicad_pcb").exists():  # E298: keep the rollback only if it ends no worse
                try:
                    pre = reroute._score(work / "pre_rollback.kicad_pcb", work / "input.kicad_pcb", work)
                    post = reroute._score(out, work / "input.kicad_pcb", work)
                    info["rollback"]["score_pre"], info["rollback"]["score_post"] = pre, post
                    if post > pre:
                        shutil.copyfile(work / "pre_rollback.kicad_pcb", out)
                        info["rollback"]["reverted"] = True
                except Exception as e:  # noqa: BLE001
                    info["rollback"]["score_error"] = str(e)[:100]
            snaps.snap(out, "reroute")
            if budget_s - (time.monotonic() - t0) >= STUB_MIN_S:'''
assert t.count(a2) == 1
t = t.replace(a2, b2)
p.write_text(t)
