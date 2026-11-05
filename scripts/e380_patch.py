p = "router/fr_keepout/__main__.py"
s = open(p).read()
old = '''        with open(work / "freerouting.log", "w") as log:
            try:
                subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, timeout=left, cwd=work)
                info["freerouting_exit"] = "ok"
            except subprocess.TimeoutExpired:
                info["freerouting_exit"] = "killed"
'''
new = '''        info["jvm_heap"] = os.environ.get("JAVA_TOOL_OPTIONS") or "default (tools/freerouting sets no -Xmx)"
        with open(work / "freerouting.log", "w") as log:
            try:
                subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, timeout=left, cwd=work)
                info["freerouting_exit"] = "ok"
            except subprocess.TimeoutExpired:
                info["freerouting_exit"] = "killed"
        # E380: Freerouting can exit ok with no session (E379): run it once more on the same DSN for the time left
        if not (ses.exists() and ses.stat().st_size > 0):
            left2, jt2 = base.plan(budget_s - RIPUP_RESERVE_S, time.monotonic() - t0)
            info["no_session_first"] = {"log_tail": (work / "freerouting.log").read_text(errors="replace")[-300:]}
            shutil.copyfile(work / "freerouting.log", work / "freerouting.first.log")
            if jt2 >= 5:
                cmd2 = [c for c in cmd if not c.startswith("--router.job_timeout=")] + [f"--router.job_timeout={base._hms(jt2)}"]
                with open(work / "freerouting.log", "w") as log:
                    try:
                        subprocess.run(cmd2, stdout=log, stderr=subprocess.STDOUT, timeout=left2, cwd=work)
                        info["freerouting_retry_exit"] = "ok"
                    except subprocess.TimeoutExpired:
                        info["freerouting_retry_exit"] = "killed"
'''
assert old in s
s = s.replace(old, new)
old2 = '''        print(json.dumps({**info, "output": "no session", "error": "Freerouting wrote no session; see "
                          + str(work / "freerouting.log")}))
        sys.exit(2)
'''
new2 = '''        # E380: never lose the board: keep the input copper (pre-FR) so the run still scores
        shutil.copyfile(inp, out)
        info["output"] = "no session: input kept"
        info["error"] = "Freerouting wrote no session twice; see " + str(work / "freerouting.log")
        print(json.dumps(info), file=sys.stderr, flush=True)
'''
assert old2 in s
s = s.replace(old2, new2)
open(p, "w").write(s)
