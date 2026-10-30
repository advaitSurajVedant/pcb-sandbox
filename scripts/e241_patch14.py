p="router/core/spine.py"
s=open(p).read()
old="                    q, w_ = spine_search(D, x0, y0, nx, ny, hw, rowhw, sa, sb, ta[1], tb[1], [], [(sa, pa_dir), (sb, pb_dir)])\n"
new="""                    if not all(0 <= (u_[0] - x0) / RES < nx - 1 and 0 <= (u_[1] - y0) / RES < ny - 1 for u_ in (sa, sb)):
                        q, w_ = None, "spine start outside window"
                    else:
                        q, w_ = spine_search(D, x0, y0, nx, ny, hw, rowhw, sa, sb, ta[1], tb[1], [], [(sa, pa_dir), (sb, pb_dir)])
"""
assert s.count(old)==1
open(p,"w").write(s.replace(old,new))
