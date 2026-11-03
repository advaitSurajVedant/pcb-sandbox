from pathlib import Path
p = Path("router/fr_keepout/lane_ribbon.py")
t = p.read_text()
old = "        tok = toks.get(ln[\"net\"])\n        pts = ln[\"pts\"]\n        eps = None\n"
new = "        tok = toks.get(ln[\"net\"])\n        if ln.get(\"pts2\"):  # E315: lane through a via row: whole fixed wire + via, no stand-ins\n            ln[\"skip\"] = True\n            continue\n        pts = ln[\"pts\"]\n        eps = None\n"
assert old in t; t = t.replace(old, new, 1)
old = '''            wires += "    (wire (path %s %d  %s)(net %s)(type fix))\\n" % (
                ln["layer"], int(ln["w"] * 1000), "  ".join("%s %s" % (_um(x), _um(-y)) for x, y in ln["pts"]), tok)
            FIXED_WHOLE.append(ln["net"])
'''
new = old + '''            if ln.get("pts2"):  # E315: second half on the other layer + the via
                wires += "    (wire (path %s %d  %s)(net %s)(type fix))\\n" % (
                    ln["layer2"], int(ln["w"] * 1000), "  ".join("%s %s" % (_um(x), _um(-y)) for x, y in ln["pts2"]), tok)
                wires += "    (via %s %s %s (net %s)(type fix))\\n" % (_via_name(text, ln["vd"]), _um(ln["via"][0]), _um(-ln["via"][1]), tok)
'''
assert old in t; t = t.replace(old, new, 1)
t = t.replace("def apply(text: str, lanes: list) -> str:", '''def _via_name(text: str, vd: float) -> str:
    """E315: the DSN padstack name of the via of diameter vd (mm); else the first via padstack the DSN lists."""
    names = re.findall(r'\\(via\\s+("[^"]+"|\\S+)', text)
    for nm in names:
        mo = re.search(r"_(\\d+):(\\d+)_um", nm)
        if mo and abs(int(mo.group(1)) - vd * 1000) < 2:
            return nm
    return names[0] if names else '"Via[0-1]_%d:300_um"' % round(vd * 1000)


def apply(text: str, lanes: list) -> str:''', 1)
p.write_text(t)
