import re
p='router/fr_keepout/__main__.py'
s=open(p).read()
s=s.replace('''    if "--bundle-finish" in a:  # E066
''','''    if "--bundle-finish-chain" in a:  # E067: only read together with --bundle-finish
        a.remove("--bundle-finish-chain")
        bundle_step.CHAIN = True
    if "--bundle-finish" in a:  # E066
''',1)
open(p,'w').write(s)
p='router/fr_keepout/bundle_step.py'
s=open(p).read()
s=s.replace("ENABLED = False\n","ENABLED = False\nCHAIN = False   # E067: push neighbour bundles along (bundle-finish-v2)\n",1)
s=s.replace('env = dict(os.environ, PYTHONPATH=str(ROOT))','env = dict(os.environ, PYTHONPATH=str(ROOT))\n    env.pop("BUNDLE_CHAIN", None)\n    if CHAIN:\n        env["BUNDLE_CHAIN"] = "2"',1)
s=s.replace('''"BUNDLE_FINISH acted=%d opens_before=%d opens_after=%d tries=%d kept=%d s=%.0f reason=%s" % (
        info["acted"], info["opens_before"], info["opens_after"], info["tries"], info["kept"], info["s"],
        info["reason"])''','''"BUNDLE_FINISH acted=%d opens_before=%d opens_after=%d tries=%d kept=%d s=%.0f reason=%s%s" % (
        info["acted"], info["opens_before"], info["opens_after"], info["tries"], info["kept"], info["s"],
        info["reason"], (" chain=%d" % info.get("chain", 0)) if CHAIN else "")''',1)
s=s.replace('''info["tries"], info["kept"] = int(res.get("tried", 0)), int(res.get("kept", 0))''','''info["tries"], info["kept"] = int(res.get("tried", 0)), int(res.get("kept", 0))
                    info["chain"] = int(res.get("chain", 0))''',1)
open(p,'w').write(s)
p='router/bundle_finish/finish.py'
s=open(p).read()
s=s.replace("import json\n","import json\nimport os\n",1)
s=s.replace('''    out = dict(before_unconn=bu, tried=0, kept=0, drc_before=bc)''','''    out = dict(before_unconn=bu, tried=0, kept=0, drc_before=bc, chain=0)
    depth_max = int(os.environ.get("BUNDLE_CHAIN", "0") or 0)   # E067: 0 = v1 behaviour''',1)
s=s.replace('''                moved = shift_bundle(m.b, r["members"], d, sg)
                pcbnew.SaveBoard(str(tmp), m.b)
                _sidecars(work, tmp)
                m = Model(tmp, SCALE, CMIN)
                A, Bq = _ends(m.b, ia, ib)
                r = m.solve(net, A[:2], Bq[:2], 1500000, A[2], Bq[2])
''','''                done = set(r["members"])
                moved = shift_bundle(m.b, r["members"], d, sg)
                pcbnew.SaveBoard(str(tmp), m.b)
                _sidecars(work, tmp)
                m = Model(tmp, SCALE, CMIN)
                A, Bq = _ends(m.b, ia, ib)
                r = m.solve(net, A[:2], Bq[:2], 1500000, A[2], Bq[2])
                depth = 1
                while r["reach"] == "bundle" and depth <= depth_max - 1 and time.monotonic() - t0 <= budget_s:
                    nxt = [u for u in r["members"] if u not in done]   # the neighbours the shift ran into
                    if not nxt:
                        break
                    done |= set(nxt)
                    moved += shift_bundle(m.b, nxt, d, sg)
                    depth += 1
                    pcbnew.SaveBoard(str(tmp), m.b)
                    _sidecars(work, tmp)
                    m = Model(tmp, SCALE, CMIN)
                    A, Bq = _ends(m.b, ia, ib)
                    r = m.solve(net, A[:2], Bq[:2], 1500000, A[2], Bq[2])
                if depth > 1:
                    out["chain"] = max(out["chain"], depth)
''',1)
open(p,'w').write(s)
