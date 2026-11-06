import sys
import pcbnew
for f in sys.argv[1:]:
    b = pcbnew.LoadBoard(f)
    print(f, len(b.GetTracks()))
