import sys
sys.path.insert(0, "scripts")
import e266_split as S
ap = S.ap
inp = sys.argv[1]
bi = ap.parse_board(inp)
bs = ap.find_bundles(bi, inp, ap.ratsnest(bi, max_pads=5000))
for b in bs:
    r = max(b["pitch_a"], b["pitch_b"]) / max(min(b["pitch_a"], b["pitch_b"]), 1e-6)
    print(len(b["nets"]), b["order"], round(b["pitch_a"], 2), round(b["pitch_b"], 2), round(r, 1), [tuple(round(v, 1) for v in e) for e in b["ends_a"][:2]], [tuple(round(v, 1) for v in e) for e in b["ends_b"][:2]], list(b.keys()) if b is bs[0] else "")
