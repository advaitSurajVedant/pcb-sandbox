p = "router/core/spine.py"
s = open(p).read()
s = s.replace("def esc_legs(b, own_nets, extra, es, nets, c, t, order, Le,", "def esc_legs(b, own_nets, extra, es, nets, c, t, out, order, Le,")
s = s.replace("slots[i] = tuple(np.array(c) - t * Le + nrm", "slots[i] = tuple(np.array(c) + np.array(out, float) * Le + nrm")
s = s.replace("ca, pa_dir, oa_, Le,", "ca, pa_dir, pa_dir, oa_, Le,")
s = s.replace("cb, tuple(-np.array(pb_dir)), ob2_, Le,", "cb, tuple(-np.array(pb_dir)), pb_dir, ob2_, Le,")
open(p, "w").write(s)
