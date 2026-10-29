p='router/core/guided.py'
s=open(p).read()
s=s.replace("""        nx = int((max(q[0] for q in allp) + MARGIN - x0) / H) + 2
        ny = int((max(q[1] for q in allp) + MARGIN - y0) / H) + 2
        if nx * ny > MAXCELLS:
            rep["fails"].append([i, "big", nx, ny])
            continue
""","""        for hh in (0.05, 0.1, 0.15, 0.2):   # a long wire's window is coarser (the stubs at the pads stay exact)
            set_h(hh)
            nx = int((max(q[0] for q in allp) + MARGIN - x0) / H) + 2
            ny = int((max(q[1] for q in allp) + MARGIN - y0) / H) + 2
            if nx * ny <= MAXCELLS:
                break
        if nx * ny > MAXCELLS:
            rep["fails"].append([i, "big", nx, ny])
            continue
        rep.setdefault("h_used", {})[str(H)] = rep.get("h_used", {}).get(str(H), 0) + 1
""")
s=s.replace("import ribbons as R  # noqa: E402\\nfrom ribleg import _mark_seg  # noqa: E402","import ribbons as R  # noqa: E402\\nimport ribleg  # noqa: E402\\nfrom ribleg import _mark_seg  # noqa: E402")
s=s.replace("import ribbons as R  # noqa: E402\nfrom ribleg import _mark_seg  # noqa: E402","import ribbons as R  # noqa: E402\nimport ribleg  # noqa: E402\nfrom ribleg import _mark_seg  # noqa: E402")
s=s.replace("def hole_rule(","def set_h(h):\n    \"\"\"grid step (mm) for the next wire's window; ribleg's mask helper reads its own copy\"\"\"\n    global H\n    H = h\n    ribleg.H = h\n\n\ndef hole_rule(",1)
open(p,'w').write(s)
