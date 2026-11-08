import sys, glob, os, re, time
for d in sys.argv[1:]:
    print("==", d)
    for f in sorted(glob.glob(d + "/freerouting*.log")) + sorted(glob.glob(d + "/*.ses")):
        st = os.stat(f)
        print(os.path.basename(f), st.st_size, time.strftime("%m-%d %H:%M:%S", time.localtime(st.st_mtime)))
    for f in sorted(glob.glob(d + "/freerouting*.log")):
        L = open(f, errors="replace").read().splitlines()
        keys = [l for l in L if re.search(r"unrouted|incomplete|completed|finished|Pass|pass #|routed", l)]
        print(os.path.basename(f), len(L), "lines;", "first:", (keys[:1] or [""])[0][:150])
        print("   last:", (keys[-2:] or [""])[-2:])
