p = "router/fr_keepout/pour.py"
s = open(p).read()
s = s.replace('''            new = _score(cand, input_board)
        except Exception as e:
            info.setdefault("errors", []).append(f"{len(items)} pours''', '''            new = _score(cand, input_board)
            state["gain"] = len(new[0]) < len(state["cur"][0])
        except Exception as e:
            info.setdefault("errors", []).append(f"{len(items)} pours''')
s = s.replace('''            if len(state["cur"][0]) >= 0 and state.get("last_nogain"):
                return []''', '''            if not state.get("gain"):
                return []''')
s = s.replace('''        info["tried"] += len(items)
        try:
            pairs_f''', '''        info["tried"] += len(items)
        state["gain"] = False
        try:
            pairs_f''')
open(p, "w").write(s)
