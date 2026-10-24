"""/usr/bin/python3 scripts/e068_part1.py : E068 part 1 table -> runs/builder/e068/part1.md (informational)."""
import glob
import json
import sys

import pcbnew

sys.path.insert(0, ".")
from router.bundle_finish.finish import drc, opens  # noqa: E402

M = 1e6
BOARDS = ["nunchuk_rf_hw_NunchukRF_V3", "ponchoeduciaaiot_ponchoeduciaaiot", "pwm-2420-lus_pwm-2420-lus"]
out = []


def padinfo(b, x, y):
    best = None
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            p = pd.GetPosition()
            d = ((p.x - x * M) ** 2 + (p.y - y * M) ** 2) ** .5 / M
            if best is None or d < best[0]:
                best = (d, fp.GetReference(), pd.GetNumber(), pd)
    return best


def copper(b, ref, num, net):
    """on designer board: widths of tracks touching pad, vias within 1mm, zones of net on pad"""
    pd = [p for fp in b.GetFootprints() if fp.GetReference() == ref for p in fp.Pads() if p.GetNumber() == num]
    if not pd:
        return "nopad"
    pd = pd[0]
    pp = pd.GetPosition()
    bb = pd.GetBoundingBox()
    ws, vias, zones = [], 0, []
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            q = t.GetPosition()
            if ((q.x - pp.x) ** 2 + (q.y - pp.y) ** 2) ** .5 < 1e6 + bb.GetWidth() / 2:
                vias += 1
        elif bb.Contains(t.GetStart()) or bb.Contains(t.GetEnd()):
            ws.append(round(t.GetWidth() / M, 3))
    for z in b.Zones():
        if z.GetNetname() == net:
            for L in (pcbnew.F_Cu, pcbnew.B_Cu):
                if z.IsOnLayer(L) and z.HitTestFilledArea(L, pp):
                    zones.append(b.GetLayerName(L))
    return f"trk{sorted(set(ws))} via{vias} zone{zones}"


for bd in BOARDS:
    des = glob.glob(f"{__import__('os').path.expanduser('~/pcb-data/pcbench')}/{bd}/*.kicad_pcb")
    db = pcbnew.LoadBoard(des[0]) if des else None
    ds = db.GetDesignSettings() if db else None
    out.append(f"\n## {bd}\ndesigner: {des[:1]} min track {ds.m_TrackMinWidth/M if ds else '?'} clr {ds.m_MinClearance/M if ds else '?'}"
               f" via {ds.m_ViasMinSize/M if ds else '?'}")
    for r in (1, 2, 3):
        R = glob.glob(f"runs/eval/fr-keepout@v40-e11-r{r}/dev-v2-rs2/pcbench__{bd}/s0/routed.kicad_pcb")[0]
        b = pcbnew.LoadBoard(R)
        nc = b.GetDesignSettings().m_NetSettings.GetDefaultNetclass()
        rep = drc(R)
        op = opens(rep)
        out.append(f"\nrun {r}: {len(op)} opens; v40 default width {nc.GetTrackWidth()/M}")
        for net, ia, ib in op:
            row = []
            for it in (ia, ib):
                x, y = it["pos"]["x"], it["pos"]["y"]
                d, ref, num, pd = padinfo(b, x, y)
                row.append(f"{ref}.{num}(d{d:.2f},{pd.GetSizeX()/M:.2f}x{pd.GetSizeY()/M:.2f}) "
                           f"{copper(db, ref, num, net) if db and d < 0.3 else '-'}")
            out.append(f"- {net}: {row[0]} || {row[1]}")
open("runs/builder/e068/part1.md", "w").write("# E068 part 1 (informational)\n" + "\n".join(out) + "\n")
print(len(out))
