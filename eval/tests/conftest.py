"""Shared fixtures: build mutated copies of the ecc83-pp demo board (KiCad 9.0, 2 layers, 15 footprints)."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from eval import sexpr
from eval.sexpr import Q

FIX = Path(__file__).parent / "fixtures"
BOARD = FIX / "ecc83-pp.kicad_pcb"
PRO = FIX / "ecc83-pp.kicad_pro"
TRACKS = ("segment", "arc", "via")


def footprint(tree, ref: str):
    for fp in sexpr.children(tree, "footprint"):
        for p in sexpr.children(fp, "property"):
            if p[1] == "Reference" and p[2] == ref:
                return fp
    raise KeyError(ref)


def strip_tracks(tree):
    tree[:] = [c for c in tree if sexpr.head(c) not in TRACKS]


def strip_zone_fills(tree):
    for z in sexpr.children(tree, "zone"):
        z[:] = [c for c in z if sexpr.head(c) != "filled_polygon"]


def add_short(tree):
    """B.Cu segment on P4 pad 1's net from pad 1 to pad 2 (another net): footprint P4 is at rotation 0."""
    fp = footprint(tree, "P4")
    at = sexpr.find(fp, "at")
    assert len(at) == 3 or float(at[3]) == 0, "helper assumes an unrotated footprint"
    fx, fy = float(at[1]), float(at[2])
    pads = {str(p[1]): p for p in sexpr.children(fp, "pad")}
    (x1, y1), (x2, y2) = [(fx + float(sexpr.find(pads[n], "at")[1]), fy + float(sexpr.find(pads[n], "at")[2]))
                          for n in ("1", "2")]
    net = sexpr.find(pads["1"], "net")
    seg = ["segment", ["start", f"{x1:g}", f"{y1:g}"], ["end", f"{x2:g}", f"{y2:g}"], ["width", "0.8"],
           ["layer", Q("B.Cu")], ["net", net[1]], ["uuid", Q("11111111-2222-3333-4444-555555555555")]]
    tree.append(seg)
    assert sexpr.find(pads["1"], "net")[2] != sexpr.find(pads["2"], "net")[2]


def to_kicad10_nets(tree):
    """Rewrite KiCad 9 net syntax to name-only references: (net 3 "GND") / (net 3) -> (net "GND")."""
    netmap = {n[1]: n[2] for n in sexpr.children(tree, "net")}

    def walk(node):
        for i, c in enumerate(node):
            if not isinstance(c, list):
                continue
            if sexpr.head(c) == "net" and len(c) >= 2 and not isinstance(c[1], Q):
                node[i] = ["net", Q(netmap[c[1]])]
            elif sexpr.head(c) == "net_name":
                node[i] = None
            else:
                walk(c)
        node[:] = [c for c in node if c is not None]

    tree[:] = [c for c in tree if sexpr.head(c) != "net"]  # top-level declarations dropped
    walk(tree)


@pytest.fixture
def variant(tmp_path):
    """variant(name, mutate=None, pro=None, pro_file=True) -> path of a mutated copy of the fixture board.

    mutate(tree) edits the parsed board in place; pro(dict) edits the parsed .kicad_pro in place.
    The board is re-serialized by eval.sexpr.dump, so formatting always differs from the original.
    """
    def make(name: str, mutate=None, pro=None, pro_file: bool = True) -> Path:
        d = tmp_path / name
        d.mkdir()
        out = d / BOARD.name
        if mutate is None:
            shutil.copyfile(BOARD, out)
        else:
            tree = sexpr.parse_file(BOARD)
            mutate(tree)
            out.write_text(sexpr.dump(tree) + "\n")
        if pro_file:
            pj = json.loads(PRO.read_text())
            if pro is not None:
                pro(pj)
            out.with_suffix(".kicad_pro").write_text(json.dumps(pj, indent=2))
        return out

    return make
