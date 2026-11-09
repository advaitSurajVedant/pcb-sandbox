s=open("scripts/e469_s4.py").read()
s=s.replace('lay_ph0 = lay_ph(','fp_mm = sum(conn.values()); fp_ph = lay_ph([(p[1], p[2], p[3], p[4], p[5]) for i, p in enumerate(pieces) if i in connidx])\nlay_ph0 = lay_ph(')
s=s.replace('lay_pad_hit_mm_after=round(lay_ph1, 1),','lay_pad_hit_mm_after=round(lay_ph1 + fp_ph, 1), lay_pad_hit_old_only=round(lay_ph1, 1), first_piece_pad_hit=round(fp_ph, 1), ribbon_plus_first_mm=round(tot_new + fp_mm, 1), start_minus_fan_max=max([abs(math.dist(q["fp"][0], q["lb"])) for g in groups for q in g["G"] if q.get("fp")] or [0]), no_path=[q["pin"] for g in groups for q in g["G"] if not q.get("fp")], nets_ends=ends_report,')
s=s.replace('fit = collections.Counter(); joined','''pinsn = collections.Counter(q["net"] for g in groups for q in g["G"])
ends_report = {n: [pinsn[n], len([1 for e in lay_ends[n]])] for n in lay_ends if pinsn[n] != 2}
fit = collections.Counter(); joined''',1)
open("scripts/e469_s4.py","w").write(s)
