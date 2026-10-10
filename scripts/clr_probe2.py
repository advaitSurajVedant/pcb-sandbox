import sys
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
for fp in b.GetFootprints():
    if fp.GetReference() in ("MNT3", "C101"):
        for p in fp.Pads():
            print(fp.GetReference(), p.GetNumber(), p.GetOwnClearance(p.GetLayer()) / 1e6, p.GetLocalClearance() if hasattr(p, "GetLocalClearance") else None, p.GetBoundingBox().GetWidth() / 1e6)
