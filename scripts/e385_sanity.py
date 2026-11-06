"""Sanity: DSN of the untouched routed board with every wire protected; does Freerouting see violations/unrouted?"""
import sys
sys.path.insert(0, "scripts")
import section_route as SR
from pathlib import Path

short = sys.argv[1]
name = SR.BOARDS[short]
rd = SR.SUITE / name / "s0"
W = SR.OUT / "s2work" / short / "sanity"
W.mkdir(parents=True, exist_ok=True)
base = SR.OUT / "s2work" / short / "base.kicad_pcb"
dsn, minima = SR.make_dsn(base, rd / "input.kicad_pcb", {"GND"}, W, [-300, -300, 300, 300])
print(dsn)
