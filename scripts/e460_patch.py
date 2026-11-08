p = 'router/fr_keepout/lane_ribbon_lay.py'
s = open(p).read()
if 'E460_LOG' in s:
    raise SystemExit('already patched')
s = s.replace("def search(obst, Wr, s, e, turn=0.5,", "def _search_impl(obst, Wr, s, e, turn=0.5,", 1)
s = s.replace("""    path.append(s)
    return path[::-1]


def corners(""", """    path.append(s)
    return path[::-1]


E460_LOG = __import__("os").environ.get("E460_LOG", "") == "1"   # E460: reason log per group (diagnosis only, no behaviour change)
SWL = []


def search(*a, **k):
    r = _search_impl(*a, **k)
    if E460_LOG:
        SWL.append(SEARCH_WHY[0] if r is None else ("short" if len(r) * G < MIN_RUN else "found"))
    return r


def corners(""", 1)
s = s.replace("""        print('group start %.1f s' % (time.time() - T0), file=sys.stderr, flush=True)
""", """        print('group start %.1f s' % (time.time() - T0), file=sys.stderr, flush=True)
        _d0 = (len(SWL), len(DBG), len(STOPS))
""", 1)
s = s.replace("""            rec.update(laid=False, why="no_path"); groups_out.append(rec); continue""", """            if E460_LOG:
                rec.update(r460=dict(search=dict(_c460(SWL[_d0[0]:])), dbg=dict(_c460(x.split()[0] for x in DBG[_d0[1]:])), pads=dict(_c460(x for x in DBG[_d0[1]:] if x.startswith("pad"))), stops=[x for x in STOPS[_d0[2]:] if x.get("kind") == "pad"][:6]))
            rec.update(laid=False, why="no_path"); groups_out.append(rec); continue""", 1)
s = s.replace("""                    rec.update(laid=False, why="short_blocked"); groups_out.append(rec); continue""", """                    if E460_LOG:
                        rec.update(r460=dict(dbg=dict(_c460(DBG[_d0[1]:])), stops=STOPS[_d0[2]:][:6]))
                    rec.update(laid=False, why="short_blocked"); groups_out.append(rec); continue""", 1)
s = s.replace("def _stop(kind,", "def _c460(it):\n    import collections\n    return collections.Counter(it)\n\n\ndef _stop(kind,", 1)
open(p, 'w').write(s)
print('ok')
