import glob, collections, pcbnew
for f in sorted(glob.glob('runs/builder/e492/O/stages/*.kicad_pcb')):
    b=pcbnew.LoadBoard(f); m=collections.Counter()
    for t in b.GetTracks():
        n=t.GetNetname()
        if t.GetClass()=='PCB_TRACK' and n.endswith(('KK0','KK1','KK2')):
            m[n[-3:]]+=t.GetLength()/1e6
    print(f.split('/')[-1][:14], {k:round(v) for k,v in sorted(m.items())})
