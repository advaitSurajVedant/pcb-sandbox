"""e9 zone refill, the pcbnew half (run by eval/refill.py under the system Python that has KiCad's pcbnew module).

    /usr/bin/python3 eval/refill_pcbnew.py <in.kicad_pcb> <out.kicad_pcb>

Loads <in> with the .kicad_pro/.kicad_dru beside it (same stem: the rule set), fills every copper zone that is not a
rule area, saves <out>. Prints one JSON line {"ok", "zones", "pcbnew"}. Never imports anything from eval/.
"""
import json
import sys

import pcbnew


def main() -> int:
    src, out = sys.argv[1], sys.argv[2]
    board = pcbnew.LoadBoard(src)
    if board is None:
        print(json.dumps({"ok": False, "error": f"pcbnew could not load {src}"}))
        return 1
    zones = [z for z in board.Zones() if not z.GetIsRuleArea()]
    if zones:
        board.BuildConnectivity()
        todo = pcbnew.ZONES()
        for z in zones:
            todo.append(z)
        pcbnew.ZONE_FILLER(board).Fill(todo)
    ok = bool(pcbnew.SaveBoard(out, board))
    print(json.dumps({"ok": ok, "zones": len(zones), "pcbnew": pcbnew.Version()}))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
