"""pcb-x0cy item 1: write scripts/gridroute_island.py = router/fr_keepout/gridroute.py with comp() repaired
(whole island by breadth-first search over GetConnectedTracks / GetConnectedPads; the stock call passes a Python
list where pcbnew 9.0.8 wants std::vector<KICAD_T> and raises TypeError, caught by a bare except)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "router/fr_keepout/gridroute.py").read_text()
old = """        try:
            got = [it] + list(conn.GetConnectedItems(it, [pcbnew.PCB_TRACE_T, pcbnew.PCB_VIA_T, pcbnew.PCB_PAD_T]))
        except Exception:
            got = [it]
        return {x.m_Uuid.AsString(): x for x in got}
"""
new = """        seen = {it.m_Uuid.AsString(): it}
        todo = [it]
        while todo:
            cur = todo.pop()
            try:
                nxt = list(conn.GetConnectedTracks(cur)) + list(conn.GetConnectedPads(cur))
            except Exception:
                nxt = []
            for x in nxt:
                k = x.m_Uuid.AsString()
                if k not in seen and x.GetNetCode() == it.GetNetCode():
                    seen[k] = x
                    todo.append(x)
        return seen
"""
assert old in src
(ROOT / "scripts/gridroute_island.py").write_text(src.replace(old, new, 1))
