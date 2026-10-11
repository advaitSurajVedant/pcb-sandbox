---
name: pcbnew-island-call
description: pcbnew 9.0.8 GetConnectedItems raises TypeError on a Python list; use GetConnectedTracks/GetConnectedPads BFS
metadata:
  type: reference
---

In KiCad 9.0.8 pcbnew, conn.GetConnectedItems(item, [types]) raises TypeError (no KICAD_T vector exposed). GetConnectedTracks(item) and GetConnectedPads(item) work (direct neighbours only: BFS for the island). gridroute.py comp() swallows the error, so the fallback routes item-to-item (pcb-x0cy).
