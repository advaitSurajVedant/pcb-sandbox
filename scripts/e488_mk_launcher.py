from pathlib import Path
R = Path("/home/advait/pcb-sandbox")
s = (R / "router/e487_launch.py").read_text()
head_end = s.index("import json, os")
s = '''"""E488 (from e487_launch.py): karabas-nano, arms A, A2 (two plain copies = noise band) and C (designer's whole-net copper of the
11 bus nets J5-RN5/RN5-U6 (KB4-KB7), J6-U2 (D3-D6), J5-U6 (SPECIAL, MAGIC, TURBO) held: type fix, E487_LOCK_BUS=1, plan data/trunks-e488).
Same router flags, env and time formula as E487. Launch (bare): tools/gpu-run e488 uv run python router/e488_launch.py
Rows: runs/builder/e488/karabas/<arm>/rows.json (opens, classes, vias, bus wire mm and vias at import and final). Dry: --dry."""
''' + s[head_end:]
reps = [
    ('OUT = ROOT / "runs/builder/e487"', 'OUT = ROOT / "runs/builder/e488/karabas"'),
    ('BOARD = "pcbench__Aleste-520EX_aleste"', 'BOARD = "pcbench__karabas-nano_karabas-nano-revB"'),
    ('KEY = "1efb10c525127ea8"', 'KEY = "c82febb9497cd46e"'),
    ('KK = ["/Clocks & CRTC/KK0", "/Clocks & CRTC/KK1", "/Clocks & CRTC/KK2"]',
     'KK = ["/KB4", "/KB5", "/KB6", "/KB7", "/D3", "/D4", "/D5", "/D6", "/SPECIAL", "/MAGIC", "/TURBO"]\nPAIRS = [(0, 1), (1, 2), (2, 3), (4, 5), (5, 6), (6, 7)]'),
    ('BUS_DIR = {"B": "data/trunks-e485-F", "C": "data/trunks-e484"}', 'BUS_DIR = {"C": "data/trunks-e488"}'),
    ('for i in range(2)', 'for i, _ in enumerate(PAIRS)'),
    ('a._side_by_side(segs[KK[i]], segs[KK[i + 1]])', 'a._side_by_side(segs[KK[PAIRS[i][0]]], segs[KK[PAIRS[i][1]]])'),
    ('a._side_by_side(segs.get(KK[i]), segs.get(KK[i + 1]))', 'a._side_by_side(segs.get(KK[PAIRS[i][0]]), segs.get(KK[PAIRS[i][1]]))'),
    ('wire_mm={n[-3:]:', 'wire_mm={n:'),
    ('"""full plan for B/C: base plan minus KK wires plus the bus (all bus wires/vias type fix). Returns path."""\n    base = json.load(open(ROOT / "data/trunks" / (KEY + ".json")))\n    bus = json.load(open(ROOT / BUS_DIR[arm] / (KEY + ".json")))\n    base["segments"] = [s for s in base["segments"] if s["net"] not in KK] + [dict(s, type="fix") for s in bus["segments"]]\n    base["vias"] = [v for v in base.get("vias", []) if v["net"] not in KK] + [dict(v, type="fix") for v in bus.get("vias", [])]\n',
     '"""full plan for C: data/trunks-e488 (base plan minus the bus nets plus the designer copper, type fix). Returns path."""\n    base = json.load(open(ROOT / BUS_DIR[arm] / (KEY + ".json")))\n'),
    ('segments"] if s["net"] == n]', 'segments"] if s["net"] == n]'),
    ('board="Aleste"', 'board="karabas"'),
]
for a, b in reps:
    assert a in s, a[:60]
    s = s.replace(a, b)
# no Aleste checker / crossers on karabas
s = s.replace('row["final"]["chk_hits"] = checker(board_bus_plan(fin, arm + "-final"), "e487_" + arm + "_final")', 'pass')
s = s.replace('row["import"]["chk_hits"] = checker(board_bus_plan(f, arm + "-import"), "e487_" + arm + "_import")', 'pass')
s = s.replace('''                cr = crossers(arm, fin)
                row["crossers_open"] = [n for n in cr if n in set(open_nets)]
''', '''                pass
''')
s = s.replace('''                            planned_check_hits=checker(BUS_DIR[a_], "e487s3_" + a_))
            ref = ROOT / "runs/builder/e477/s4/work/A-aleste/routed.kicad_pcb"
            cr = crossers(a_, ref)
            (OUT / ("crossers_%s.txt" % a_)).write_text("\\n".join(cr) + "\\n")
            info[a_]["crossers_vs_E477_A_board"] = len(cr)
''', '''                            planned_check_hits="not run (checker is Aleste-only)")
''')
s = s.replace('"E487_LOCK_BUS"):', '"E487_LOCK_BUS"):')
s = s.replace('"e487_"', '"e488_"').replace("e487s3_", "e488s3_")
(R / "router/e488_launch.py").write_text(s)
print("ok", len(s))
