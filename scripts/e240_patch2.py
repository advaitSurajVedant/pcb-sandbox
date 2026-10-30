p = "router/core/spine.py"
L = open(p).read().split("\n")
# lines 408..434 (1-based) are indented by 4 extra; rebuild the block
start = next(i for i, l in enumerate(L) if l.startswith("            pts, why, bestlen"))
end = next(i for i, l in enumerate(L) if l.startswith("            lanes = offset_lanes"))
blk = [l[4:] if l.startswith("    ") else l for l in L[start:end + 1]]
# blk is at 8-space indent again; wrap in attempt loop
new = ["        D0, bans, rep_att = D, [], []",
       "        for att in range(ATT):",
       "            D = [d.copy() for d in D0]",
       "            for (bx_, by_, bl_, br_) in bans:",
       "                i0_, j0_, r_ = int(round((bx_ - x0) / RES)), int(round((by_ - y0) / RES)), int(br_ / RES)",
       "                a_, c_ = max(i0_ - r_, 0), min(i0_ + r_ + 1, nx)",
       "                d_, e_ = max(j0_ - r_, 0), min(j0_ + r_ + 1, ny)",
       "                gx_ = (np.arange(a_, c_)[:, None] - i0_) * RES",
       "                gy_ = (np.arange(d_, e_)[None, :] - j0_) * RES",
       "                msk = gx_ ** 2 + gy_ ** 2 <= br_ ** 2",
       "                for li_ in ((bl_,) if bl_ in (0, 1) else (0, 1)):",
       "                    D[li_][a_:c_, d_:e_][msk] = -1.0"]
for l in blk:
    if l.strip() == "continue" :
        l = l.replace("continue", "break")
    new.append("    " + l if l.strip() else l)
new += ["            if pts is None:",
        "                break",
        "            dl = []",
        "            for lane_k, i in enumerate(oa):",
        "                ln = lanes[lane_k]",
        "                dl.append([(ea[i][0], ea[i][1], ln[0][2]), (ea[i][0] + pa_dir[0] * ESC, ea[i][1] + pa_dir[1] * ESC, ln[0][2])] + list(ln)",
        "                           + [(eb[i][0] + pb_dir[0] * ESC, eb[i][1] + pb_dir[1] * ESC, ln[-1][2]), (eb[i][0], eb[i][1], ln[-1][2])])",
        "            bad = check_lanes(D0, dl, x0, y0, nx, ny) if CHECK else []",
        "            rep_att.append(len(bad))",
        "            if not bad or att == ATT - 1:",
        "                break",
        "            for (bx_, by_, bl_, kind_) in bad[:40]:",
        "                bans.append((bx_, by_, -1 if kind_ == 'via' else bl_, BANR))",
        "        if pts is None:",
        "            report.append(rep)",
        "            for k in idxs:",
        "                bd[k]['dpts'], bd[k]['plan'] = None, None",
        "            continue"]
L[start:end + 1] = new
s = "\n".join(L)
s = s.replace("FAN = 4.0 ", "ATT = 6                           # E240: plan attempts per bus (each bans the spots the laid ribbon failed at)\nBANR = 0.9                        # mm radius of a ban round a failed spot\nCHECK = True\nFAN = 4.0 ", 1)
s = s.replace("rep.update(order_ok=(oa == ob_),", "rep.update(order_ok=(oa == ob_), attempts=rep_att, perm=(oa != ob_ and oa != ob_[::-1]),", 1)
open(p, "w").write(s)
