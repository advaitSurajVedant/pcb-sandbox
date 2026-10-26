p='router/bundle_finish/shift.py'
s=open(p).read()
a=s.index("    side = (vx - px)")
b=s.index("    for vx2, vy2, vr2, vn2 in vias:")
new='''    side = (vx - px) * -uy + (vy - py) * ux     # >0: via on the left of the track
    sgn = -1.0 if side >= 0 else 1.0           # bend to the other side
    off = max(need + 0.02 * MM - d, 0.05 * MM)  # sideways offset that clears the via
    cu = u * L

    def pt(s_along, s_off):
        return pcbnew.VECTOR2I(int(na.x + ux * s_along - uy * sgn * s_off), int(na.y + uy * s_along + ux * sgn * s_off))
    r = off                                     # 45 degree ramps: run along = offset
    if cu - need - r < 0 or cu + need + r > L:
        return None
    pts = [na, pt(cu - need - r, 0), pt(cu - need, off), pt(cu + need, off), pt(cu + need + r, 0), ne]
'''
s=s[:a]+new+s[b:]
open(p,'w').write(s)
