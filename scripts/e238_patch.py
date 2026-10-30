import re
p='router/core/guided.py'
s=open(p).read()
s=s.replace('''SAMENET_VIA = 0  #''','''NARROW = os.environ.get("PCB_CORE_NARROW") == "1"   # E238: lane width = pitch - clearance, exact check decides


def eps():
    """mask margin: 0.02 mm normally; under NARROW minus half a cell (the mask only proposes, the exact test decides)"""
    return -H / 2 if NARROW else 0.02


SAMENET_VIA = 0  #''',1)
b=s.index('def build_masks'); e=s.index('def astar_py')
body=s[b:e].replace('+ 0.02','+ E2').replace('    c = ob.c\n','    c = ob.c\n    E2 = eps()\n',1)
s=s[:b]+body+s[e:]
s=s.replace('''        w_iu = c.width_of(bd["nets"][i])
        wmm = w_iu / MM
        net = bd["nets"][i]
        p0,''','''        w_iu = c.width_of(bd["nets"][i])
        if NARROW and lp_n:
            w_iu = max(min(w_iu, int((lp_n - c.clr / MM) * MM)), c.minw)
        wmm = w_iu / MM
        net = bd["nets"][i]
        p0,''',1)
s=s.replace('''    qa = [P.lateral(*ea[i])''','''    lp_n = bd.get("lane_pitch") or (min(pit) if pit else 0)
    qa = [P.lateral(*ea[i])''',1)
open(p,'w').write(s)
p='router/escape/e197_stubs.py'
s=open(p).read()
s=s.replace("        self.width0 = nc.GetTrackWidth()\n","        self.width0 = nc.GetTrackWidth()\n        self.minw = ds.m_TrackMinWidth\n",1)
open(p,'w').write(s)
