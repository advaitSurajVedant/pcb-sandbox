import json
KEYS = ("min_hole_clearance", "min_clearance", "min_hole_to_hole")
for b in ("P8000", "Aleste"):
    for f in ("input", "routed"):
        d = json.load(open("runs/builder/e190/work/%s/%s.kicad_pro" % (b, f)))
        r = d["board"]["design_settings"]["rules"]
        print(b, f, [(k, r.get(k)) for k in KEYS])
