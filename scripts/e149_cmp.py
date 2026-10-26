exec(open("scripts/e149_s2.py").read().split("thr = json.load")[0])
B=g["B"]; A=g["A"]
n="kitspace_120-channel-test-board"
for f in ["unrouted","in","raw"]:
    p=UP/n/(f+".kicad_pcb")
    try:
        rows,seg,bi=B.find_bundles(p)
        import collections
        pc=collections.Counter(); 
        for q in bi["pads"]:
            if q[7]: pc[(q[6],q[8]>0)]+=1
        print(f,"bundles",len(rows),"conns",len(seg),"pads",sum(pc.values()),dict(pc))
    except Exception as e: print(f,"err",e)
