p="router/e580_launch.py"
s=open(p).read()
s=s.replace('''def main():''','''def check_inputs():
    """E581: every board's picked-positions input exists and its required count equals runs/e580/required.json."""
    req = {x["board"]: x["ours"] for x in json.load(open(ROOT / "runs/e580/required.json"))}
    bad = []
    for r in boards():
        b = r["board"]
        n = r["tiers"]["detail"]["required"]
        if not (V10 / b / "place" / "placed.kicad_pcb").is_file() or req.get(b) != n:
            bad.append(b)
    assert not bad, f"missing input or required mismatch: {bad}"
    return len(boards())


def table_ours(out):
    """E581: ours-alone opens beside the same layout's opens in Referee r1, plus its route seconds, budget, load."""
    rows = {x["board"]: x for x in read_rows(out) if x["run"] == 1}
    d580 = {x["board"]: x for x in map(json.loads, open(ROOT / "runs/e580/out/rows.jsonl")) if x["run"] == 1}
    gap = ("bobc", "ExG", "120-channel", "avr_frs", "USB-C")
    lines = ["| board | req | ours alone | Referee r1 (same layout) | designer r1 (E580) | vias alone/r1 | alone wall s | r1 route s | budget s | r1 layouts at once |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    verdict = {"cond": 0, "pos": 0, "n": 0}
    moved = []
    for r in boards():
        b = r["board"]
        m, dd = rows.get(b, {}), d580.get(b, {})
        t = r["tiers"]
        rt = (r.get("router") or {}).get("wall_s") or t.get("runtime_s")
        load = r.get("layouts_routed") or r.get("picks") or r.get("n_routed") or "?"
        lines.append(f"| {b} | {t['detail']['required']} | {m.get('opens')} | {t['detail']['unconnected_legal']} | {dd.get('opens')} | "
                     f"{m.get('vias')}/{t.get('T5_vias')} | {m.get('wall_s')} | {rt} | {r['budget_s']['route_s']} | {load} |")
        o, de = m.get("opens"), dd.get("opens")
        if o is None or de is None:
            continue
        if any(g in b for g in gap):
            verdict["n"] += 1
            verdict["cond"] += o <= max(de * 1.25, de + 2)
            verdict["pos"] += (o >= 2 * de and o >= de + 3)
        elif t["detail"]["unconnected_legal"] and abs(o - t["detail"]["unconnected_legal"]) > 0.5 * t["detail"]["unconnected_legal"]:
            moved.append(b)
    call = "CONDITIONS" if verdict["cond"] >= 3 else "POSITIONS" if verdict["pos"] >= 3 else "MIXED"
    lines += ["", f"gap boards counted {verdict['n']}/5: cond {verdict['cond']}, pos {verdict['pos']}",
              "CALL: " + call, "flat boards moved >50% v Referee r1 (void check vs designer-flat set LED/TMC/stm32): " + (",".join(moved) or "none")]
    (out / "table.md").write_text("\\n".join(lines) + "\\n")
    return lines[-3:]


def main():''',1)
s=s.replace('''    if a.table:
        print(json.dumps(table(out)))''','''    if a.positions == "ours":
        print(json.dumps({"inputs_ok": check_inputs()}))
    if a.table:
        print(json.dumps(table_ours(out) if a.positions == "ours" else table(out)))''')
s=s.replace('''    print(json.dumps(table(out)))


if''','''    print(json.dumps(table_ours(out) if POS == "ours" else table(out)))


if''')
open(p,"w").write(s)
