"""Resave a board as KiCad 9 via pcbnew, optionally refilling zones. /usr/bin/python3 pcb_resave.py in out [--refill]"""
import sys
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
if "--refill" in sys.argv:
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[2], b)
