import re
p='router/place/placer.py'
s=open(p).read()
s=s.replace("share=None, share_w: float = 1.0):\n        \"\"\"share (","share=None, share_w: float = 1.0, halo: float = 0.0):\n        \"\"\"share (",1)
s=s.replace("""            self.mg.append(MARGIN_MM + channel * min(CH_MAX, CH_PER_PIN * npin) + (ic_extra if npin > 8 else 0.0))
""","""            hx = 0.0
            if halo > 0 and fine_pitch(p["var"][0]["pads"]):  # pcb-6ixe (v10): escape halo for fine-pitch parts
                hx = halo * (min(1.0, channel) if channel > 0 else 0.0)
            self.mg.append(MARGIN_MM + channel * min(CH_MAX, CH_PER_PIN * npin) + (ic_extra if npin > 8 else 0.0) + hx)
""",1)
s=s.replace("class Problem:\n","""def fine_pitch(pads, pitch: float = 1.0, min_pads: int = 3) -> bool:
    \"\"\"v10: a part with >= min_pads pads whose closest two pad centres are <= pitch mm apart (QFN, TSSOP, SOT-23).\"\"\"
    if len(pads) < min_pads:
        return False
    best = min(math.hypot(a[1] - b[1], a[2] - b[2]) for i, a in enumerate(pads) for b in pads[i + 1:])
    return best <= pitch + 1e-9


class Problem:
""",1)
s=s.replace("corridor_room: bool = False, corridor_stats: bool = False) -> dict:\n    \"\"\"copper_edge","corridor_room: bool = False, corridor_stats: bool = False, halo: float = 0.0) -> dict:\n    \"\"\"copper_edge",1)
s=s.replace("slot_swap, corridor_room, corridor_stats)","slot_swap, corridor_room, corridor_stats, halo)")
s=s.replace("corridor_room=False, corridor_stats=False) -> dict:\n    t0","corridor_room=False, corridor_stats=False, halo=0.0) -> dict:\n    t0",1)
s=s.replace("anchor_w, ecl, share, share_w)\n        for mode","anchor_w, ecl, share, share_w, halo)\n        for mode",1)
s=s.replace("""    ap.add_argument("--slot-swap\"""","""    ap.add_argument("--halo", type=float, default=0.0, help="pcb-6ixe (v10): extra box margin (mm) per side for parts with pad pitch <= 1 mm (QFN, SOT-23, TSSOP), scaled by rung/channel; 0 = off = v4..v9")
    ap.add_argument("--slot-swap\"""",1)
open(p,'w').write(s)
