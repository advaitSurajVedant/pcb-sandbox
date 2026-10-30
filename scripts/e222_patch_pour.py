p = "router/fr_keepout/pour.py"
s = open(p).read()
s = s.replace("import json\nimport shutil", "import json\nimport os\nimport shutil")
s = s.replace('''def power_pour(out, input_board, deadline: float, clock=time.monotonic) -> dict:
    """Edit''', '''BATCH = 10   # E222: pours tried per refill + DRC; E222_OFF=1 -> one refill + DRC per pour (old path)


def power_pour(out, input_board, deadline: float, clock=time.monotonic) -> dict:
    if os.environ.get("E222_OFF") == "1":
        return power_pour_single(out, input_board, deadline, clock)
    return power_pour_batched(out, input_board, deadline, clock)


def power_pour_batched(out, input_board, deadline: float, clock=time.monotonic) -> dict:
    """E222: same accept rule per pour, but a batch of net/layer pours is added, refilled and scored once. A batch that
    is not accepted is dropped whole (the usual case); one that is accepted, or fails on an error, is split in halves
    until single pours decide. A net's next layer is tried in a later round, only if no layer has been kept for it."""
    out, input_board = Path(out), Path(input_board)
    cur = _score(out, input_board)
    info: dict = {"before": len(cur[0]), "kept": [], "tried": 0, "nets": [], "batched": True}
    cand = out.with_name(out.stem + "-pour.kicad_pcb")
    for ext in (".kicad_pro", ".kicad_dru"):
        if input_board.with_suffix(ext).exists():
            shutil.copyfile(input_board.with_suffix(ext), cand.with_suffix(ext))
    pro = input_board.with_suffix(".kicad_pro")
    pairs_f = out.with_name(out.stem + "-pairs.json")
    orders: dict[str, list[str]] = {}
    t_gain = clock()
    for net in open_nets(cur[0]):
        info["nets"].append(net)
        try:
            orders[net] = _pcbnew(["layers", str(out), net])["order"]
        except Exception as e:
            info.setdefault("errors", []).append(f"{net}: {str(e)[:80]}")
    state = {"cur": cur, "t_gain": t_gain, "stop": False}

    def trial(items):
        """items: [(net, layer)]. True when the batch is accepted as a whole (cand holds it)."""
        if clock() + MIN_S > deadline:
            info["timeout"] = True
            state["stop"] = True
            return False
        if _stalled(state["t_gain"], clock):
            info["stopped"] = "no progress (window)"
            state["stop"] = True
            return False
        info["tried"] += len(items)
        try:
            pairs_f.write_text(json.dumps(items))
            _pcbnew(["zones", str(out), str(cand), str(pro), str(pairs_f)])
            t0 = time.monotonic()
            kicad_py.run("refill", cand, cand)
            _t("refill", t0)
            new = _score(cand, input_board)
        except Exception as e:
            info.setdefault("errors", []).append(f"{len(items)} pours: {str(e)[:80]}")
            return False
        if accept(state["cur"], new):
            state["new"] = new
            return True
        return False

    def decide(items):
        """Keep the pours of `items` that pass one at a time (in order); returns the kept (net, layer) list."""
        if state["stop"] or not items:
            return []
        ok = trial(items)
        if not ok:
            if len(items) == 1 or state["stop"]:
                return []
            # an error in a batch may come from one pour only: split; a batch with no gain at all is dropped whole
            if len(state["cur"][0]) >= 0 and state.get("last_nogain"):
                return []
            h = len(items) // 2
            return decide(items[:h]) + decide(items[h:])
        if len(items) == 1:
            cand.replace(out)
            state["cur"] = state["new"]
            state["t_gain"] = clock()
            info["kept"].append(f"{items[0][0]}@{items[0][1]}")
            return list(items)
        h = len(items) // 2
        return decide(items[:h]) + decide(items[h:])

    pending = list(orders)
    depth = 0
    while pending and not state["stop"]:
        batch_all = [(n, orders[n][depth]) for n in pending if depth < len(orders[n])]
        if not batch_all:
            break
        done_nets = set()
        for i in range(0, len(batch_all), BATCH):
            for n, lay in decide(batch_all[i:i + BATCH]):
                done_nets.add(n)
            if state["stop"]:
                break
        pending = [n for n in pending if n not in done_nets and depth + 1 < len(orders[n])]
        depth += 1
    cand.unlink(missing_ok=True)
    pairs_f.unlink(missing_ok=True)
    info["after"] = len(state["cur"][0])
    return info


def power_pour_single(out, input_board, deadline: float, clock=time.monotonic) -> dict:
    """Edit''')
open(p, "w").write(s)
