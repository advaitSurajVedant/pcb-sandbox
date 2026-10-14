"""pcb-rk3p: delete tracks thinner than a per-net threshold (run with /usr/bin/python3, needs pcbnew).
usage: v24_prune.py in.kicad_pcb out.kicad_pcb thresholds.json   (json: {"*": board_min_mm, "<net>": mm, ...})
A track is removed when its width < threshold(net) - 0.001 mm; the net's own entry wins, else "*". Vias stay."""
import json
import sys

import pcbnew

MM = 1000000
TOL = 0.001


def main():
    src, dst, th = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
    b = pcbnew.LoadBoard(src)
    gone = 0
    for t in list(b.GetTracks()):
        if t.GetClass() == "PCB_VIA":
            continue
        lim = th.get(t.GetNetname(), th.get("*", 0.0))
        if t.GetWidth() / MM < lim - TOL:
            b.Remove(t)
            gone += 1
    pcbnew.SaveBoard(dst, b)
    open(dst + ".removed.json", "w").write(json.dumps({"removed": gone}))


if __name__ == "__main__":
    main()
