import re
p = "router/fr_keepout/ribbon_standin.py"
t = open(p).read()
t = t.replace('''def apply(text: str, sts: list)''', '''def dsn_layers(text: str) -> tuple[str, str]:
    """(front, back) layer names as the DSN's structure declares them (first, last); never the KiCad names."""
    names = re.findall(r'\\(structure\\b.*?(?=\\(plane|\\(boundary|\\(via|\\(rule|\\Z)', text, re.S)
    ls = re.findall(r'\\(layer\\s+("[^"]+"|[^\\s()]+)', names[0] if names else text)
    ls = [x.strip('"') if False else x for x in ls]
    return (ls[0], ls[-1]) if ls else ("F.Cu", "B.Cu")


def dsn_layer(text: str, kicad_layer: str) -> str:
    f, b = dsn_layers(text)
    return f if kicad_layer == "F.Cu" else b if kicad_layer == "B.Cu" else kicad_layer


def apply(text: str, sts: list)''', 1)
t = t.replace('''    lib, plc = "", ""
    for ps, items in by_ps.items():''', '''    lib, plc = "", ""
    front, back = dsn_layers(text)
    for ps, items in by_ps.items():''', 1)
t = t.replace('lay = "F.Cu" if ps.split("_")[1] == "F" else "B.Cu"', 'lay = front if ps.split("_")[1] == "F" else back')
open(p, "w").write(t)
p = "router/fr_keepout/lane_ribbon.py"
t = open(p).read()
t = t.replace("lib, plc = _pads_k(good)", "lib, plc = _pads_k(good, text)")
t = t.replace("def _pads_k(good: list):\n", "def _pads_k(good: list, text: str):\n    front, back = ribbon_standin.dsn_layers(text)\n")
t = t.replace('lay = "F.Cu" if ps.split("_")[1] == "F" else "B.Cu"', 'lay = front if ps.split("_")[1] == "F" else back')
t = t.replace('''ln["layer"], int(ln["w"] * 1000), "  ".join("%s %s" % (_um(x), _um(-y)) for x, y in ln["pts"]), tok)''', '''ribbon_standin.dsn_layer(text, ln["layer"]), int(ln["w"] * 1000), "  ".join("%s %s" % (_um(x), _um(-y)) for x, y in ln["pts"]), tok)''')
t = t.replace('''ln["layer"], int(ln["w"] * 1000), "  ".join("%s %s" % (_um(x), _um(-y)) for x, y in poly), k)''', '''ribbon_standin.dsn_layer(text, ln["layer"]), int(ln["w"] * 1000), "  ".join("%s %s" % (_um(x), _um(-y)) for x, y in poly), k)''')
open(p, "w").write(t)
