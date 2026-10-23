p="router/bundle_core/draw.py"
s=open(p).read()
i=s.index("    return gone\n\n    if members is not None:")
s=s[:i]+"""        if ephemeral:
            lanes[:] = [ln for ln in lanes if ln["conn"] != c["id"]]
            keep_idx = [i for i, cid in enumerate(via_owner) if cid != c["id"]]
            vias[:] = [vias[i] for i in keep_idx]
            via_owner[:] = [via_owner[i] for i in keep_idx]
            _rebuild(d, ck, lanes, vias, via_owner)
    return gone
"""
open(p,"w").write(s)
