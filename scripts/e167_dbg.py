import sys; sys.argv=["x","none"]
exec(open("scripts/e167_data.py").read().split("if __name__")[0])
w=OUT/"work/TEST_AmpOne"; bi=A.parse_board(w/"input.kicad_pcb"); br=A.parse_board(w/"routed.kicad_pcb")
seg=A.ratsnest(bi,max_pads=5000)
pidx={}
for p in br["pads"]:
    if p[7]: pidx.setdefault((p[7],round(p[0],2),round(p[1],2)),p)
nopad=0;notj=0;ok=0
for s in seg:
    pa=pidx.get((s[4],round(s[0],2),round(s[1],2)));pb=pidx.get((s[4],round(s[2],2),round(s[3],2)))
    if not pa or not pb: nopad+=1
    elif not joined(br,s[4],pa,pb): notj+=1
    else: ok+=1
print(nopad,notj,ok,len(bi["nets"]),len(br["nets"]), bi["nets"][:3], br["nets"][:3])
