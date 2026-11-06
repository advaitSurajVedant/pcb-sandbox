"""E394: export a routed board to DSN (wires included). usage: e394_export.py routed.kicad_pcb out.dsn"""
import sys
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
print(pcbnew.ExportSpecctraDSN(b, sys.argv[2]))
