"""E080: the via-free pass. Freerouting on the starter's DSN with only the layer-split nets (class "F" / "B"), each in
a net class whose circuit allows one copper layer (use_layer), so none of them gets a via. The result is imported as
ordinary (unfixed) wires into a board that Router v40 then takes as its input."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import time
from pathlib import Path

from eval import kicad_py, sexpr
from eval.baselines import freerouting as base
from router.fr_keepout import keepout, staged
from router.plan import layer_split


def _q(n: str) -> str:
    return f'"{n}"' if re.search(r'[\s()"]', n) or not n else n


def split_classes(text: str, groups: dict) -> str:
    """Replace the (single) default class by one class per layer group: groups = {layer name: [nets]}."""
    m = re.search(r"\(class\s+(\"[^\"]*\"|\S+)", text)
    start = m.start()
    rs = text.index("(rule", start)  # the class rule follows the circuit
    re_ = rs
    depth = 0
    for k in range(rs, len(text)):
        depth += (text[k] == "(") - (text[k] == ")")
        if depth == 0:
            re_ = k + 1
            break
    rule = text[rs:re_]
    end = start
    depth = 0
    for k in range(start, len(text)):
        depth += (text[k] == "(") - (text[k] == ")")
        if depth == 0:
            end = k + 1
            break
    blocks = []
    for i, (layer, nets) in enumerate(groups.items()):
        if nets:
            blocks.append(f"(class lsplit_{i} " + " ".join(_q(n) for n in nets) +
                          f"\n      (circuit\n        (use_layer {layer})\n      )\n      {rule}\n    )")
    return text[:start] + "\n    ".join(blocks) + text[end:]


def run(inp, work, cap_s: float = 120.0, info_path=None, mode: str = "conn") -> dict:
    """Split, route the F/B nets on their layer, import. Writes work/viafree.kicad_pcb. Returns the numbers."""
    t0 = time.monotonic()
    inp, work = Path(inp).resolve(), Path(work).resolve()
    work.mkdir(parents=True, exist_ok=True)
    board = work / "board.kicad_pcb"
    shutil.copyfile(inp, board)
    for ext in (".kicad_pro", ".kicad_dru"):
        if inp.with_suffix(ext).exists():
            shutil.copyfile(inp.with_suffix(ext), board.with_suffix(ext))
    res = layer_split.classify(inp, mode=mode)
    info = {k: v for k, v in res.items() if k != "nets"}
    nets = res["nets"]
    (work / "layer_split.json").write_text(json.dumps(res))
    dsn, ses = work / "board.dsn", work / "board.ses"
    kicad_py.run("export-dsn", board, dsn)
    text = dsn.read_text()
    lays = keepout.dsn_copper_layers(text)
    minima = keepout.board_minima(inp.with_suffix(".kicad_pro"))
    items = keepout.netless_items(sexpr.parse_file(inp))
    text, _ = keepout.strip_permissive_keepouts(text, keepout.permissive_zone_polygons(sexpr.parse_file(inp)))
    text, _ = keepout.power_layers_to_signal(text)
    text = keepout.clamp_dsn(keepout.patch_dsn(text, items), minima)
    text, _ = keepout.inflate_edge_keepouts(text, minima.get("min_copper_edge_clearance", 0))
    fnets = [n for n, c in nets.items() if c == "F"]
    bnets = [n for n, c in nets.items() if c == "B"]
    info["via_free_nets"] = len(fnets) + len(bnets)
    if not fnets and not bnets:
        info["via_free_routed"] = 0
        shutil.copyfile(inp, work / "viafree.kicad_pcb")
        return info
    text = staged.only_nets(text, set(fnets) | set(bnets))
    text = split_classes(text, {lays[0]: fnets, lays[-1]: bnets})
    dsn.write_text(text)
    jt = max(5, int(cap_s))
    cmd = [str(base.FREEROUTING), "-de", str(dsn), "-do", str(ses), "-mt", str(base.THREADS),
           f"--router.job_timeout={base._hms(jt)}"]
    with open(work / "freerouting-viafree.log", "w") as log:
        try:
            subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, timeout=cap_s + 30, cwd=work)
        except subprocess.TimeoutExpired:
            info["viafree_killed"] = True
    sc = base._SCORE.findall((work / "freerouting-viafree.log").read_text(errors="replace"))
    if sc:
        info["viafree_unrouted"] = int(sc[-1][1])
    if ses.exists() and ses.stat().st_size > 0:
        out = work / "viafree.kicad_pcb"
        kicad_py.run("import-ses", board, ses, out)
        info["viafree_s"] = round(time.monotonic() - t0, 1)
    if info_path:
        Path(info_path).write_text(json.dumps(info))
    return info
