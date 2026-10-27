p='router/fr_keepout/e136.py'
s=open(p).read()
s=s.replace('''        self.vd = vd or 0.8
''','''        self.vd = vd or 0.8
        # E176: other nets' pads keep the solder-mask floor (pad_to_mask + 0.01) for wires and vias, as Freerouting's --mask-clearance does
        self.mask_floor = 0.0
        if os.environ.get("PCB_PLAN_MASK", "1") == "1":
            from router.fr_keepout import keepout as _ko
            self.mask_floor = _ko.mask_clearance_floor("(clearance %d)" % round(self.c * 1000), _ko.pad_to_mask_mm(os.environ.get("E136_INPUT", "")))
        self.pad_extra = max(0.0, self.mask_floor - self.c)
''',1)
s=s.replace('''                    if circ:
                        self.add(n, i, "circ", (p.x / MM, p.y / MM, bb.GetWidth() / MM / 2))
                    else:
                        self.add(n, i, "rect", rect)''','''                    if circ:
                        self.add(n, i, "circ", (p.x / MM, p.y / MM, bb.GetWidth() / MM / 2), 0.0, self.pad_extra if n else 0.0)
                    else:
                        self.add(n, i, "rect", rect, 0.0, self.pad_extra if n else 0.0)''',1)
s=s.replace('''"lattice_cells": g.kv}''','''"lattice_cells": g.kv, "mask_floor": g.mask_floor}''',1)
s=s.replace('''    d = plan_input.load(in_pcb, required)
''','''    os.environ["E136_INPUT"] = str(in_pcb)
    d = plan_input.load(in_pcb, required)
''',1)
open(p,'w').write(s)
