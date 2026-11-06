p='scripts/window_clip.py'
s=open(p).read()
s=s.replace("r.SetStart(pcbnew.VECTOR2I(mm(B[0] - OUTSET), mm(B[1] - OUTSET))); r.SetEnd(pcbnew.VECTOR2I(mm(B[2] + OUTSET), mm(B[3] + OUTSET)))",
"ex = OUTSET + (0.6 * (len(linked) + 1) + 0.6 if linked else 0)\n    r.SetStart(pcbnew.VECTOR2I(mm(B[0] - ex), mm(B[1] - ex))); r.SetEnd(pcbnew.VECTOR2I(mm(B[2] + ex), mm(B[3] + ex)))")
# paste filter: skip tracks outside C
s=s.replace("def paste(full_lifted, clipped, imp, nets, dst, B):","def paste(full_lifted, clipped, imp, nets, dst, B):\n    Cb = [B[0] - OUTSET, B[1] - OUTSET, B[2] + OUTSET, B[3] + OUTSET] if B else None\n    ok = (lambda p: True) if not Cb else (lambda p: Cb[0] - 0.01 <= tmm(p.x) <= Cb[2] + 0.01 and Cb[1] - 0.01 <= tmm(p.y) <= Cb[3] + 0.01)",1)
s=s.replace("        if nn not in nets or net is None:\n            continue","        if nn not in nets or net is None or not (ok(t.GetStart()) and ok(t.GetEnd())):\n            continue",1)
s=s.replace("""set(json.load(open(sys.argv[5]))), sys.argv[6], None)""","""set(json.load(open(sys.argv[5]))), sys.argv[6], json.loads(sys.argv[7]) if len(sys.argv) > 7 else None)""")
s=s.replace("""str(w / "routed.json"), str(outp)],""","""str(w / "routed.json"), str(outp), json.dumps(B)],""")
open(p,'w').write(s)
