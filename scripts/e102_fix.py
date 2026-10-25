p='scripts/e102_patch.py'; t=open(p).read()
t=t.replace('shares.WINDOW and shares.stalled(t_gain)','_stalled(t_gain)')
t=t.replace('PROGRESS_LOOP and not shares.WINDOW and stall >= 2','PROGRESS_LOOP and not _window() and stall >= 2')
t=t.replace('or (shares.WINDOW and not shares.stalled(t_gain))','or (_window() and not _stalled(t_gain))')
t=t.replace('if shares.stalled(t_gain):','if _stalled(t_gain):')
t=t.replace('if shares.stalled(t_gain, clock):','if _stalled(t_gain, clock):')
t+='''
HELP = """

def _window() -> bool:
    from router.fr_keepout import shares
    return shares.WINDOW


def _stalled(t_gain, clock=time.monotonic) -> bool:
    from router.fr_keepout import shares
    return shares.WINDOW and clock() - t_gain > shares.WINDOW_S

"""
for f, anchor in (("reroute.py", "\\nMIN_S"), ("fallback.py", "\\nMIN_S"), ("pour.py", "\\nRESERVE_S")):
    pth = R / f; tx = pth.read_text(); i = tx.index(anchor)
    pth.write_text(tx[:i] + HELP + tx[i:])
'''
open(p,'w').write(t)
