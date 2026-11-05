"""Load an old-format designer board with pcbnew and save it in the current format. usage: /usr/bin/python3 scripts/e381_convert.py <in> <out>"""
import sys
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
pcbnew.SaveBoard(sys.argv[2], b)
print(len([t for t in b.GetTracks()]), "tracks")
