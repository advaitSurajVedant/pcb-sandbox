p = "router/core/spine.py"
s = open(p).read()
s = s.replace("dd = ndimage.distance_transform_edt(~m) * RES - W / 2", "dd = ndimage.distance_transform_edt(~m) * RES - W / 2 + MARG - 0.03")
s = s.replace("nrm * (shift + (k - (n - 1) / 2) * PITCH))", "nrm * (shift + (k - (n - 1) / 2) * SLOT_P))")
s = s.replace("LE_LIST = (", "SLOT_P = 0.6                     # slot pitch (legs need grid room); the stub to the lane start tapers to PITCH\nLE_LIST = (", 1)
open(p, "w").write(s)
