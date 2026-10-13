"""A placement or search version's line_gain on a placement suite from stored rows; both sides are arguments.

  uv run python scoreboard/tools/gain_composed_e7.py CONFIG.json --rules     hash the RULES text, once, before rows
  uv run python scoreboard/tools/gain_composed_e7.py CONFIG.json             build, write CONFIG's "out" once, print
  uv run python scoreboard/tools/gain_composed_e7.py CONFIG.json --check     build again and compare with "out"

Two modes, by CONFIG's "check" key.

COMPOSED ("check" = the file placed_check.py wrote; pcb-c1ii's RULING, runs/referee/pcb-c1ii/ruling.md, and the
lead's CONDITIONS A and B, runs/lead/review-201109/note-ruling.md):
  - composed run i = the reference's stored row of its run i on every STANDS board + the candidate's fresh row of
    its run i on every CHANGED board. The fresh runs hold rows of the changed boards' WHOLE plan waves and no other.
  - CONDITION B, the drift check, is read FIRST. A companion (a STANDS board of such a wave) must hash as in the
    check in every fresh run, and its mean T2 over the fresh rows must lie within max(.03, 3 x its spread) of the
    reference's stored mean, either side. When a companion misses, this tool prints the drift table and NO
    Gain-rule number (exit 3): the composed rows are informational and the 3 full runs alone give the word.
  - Rule 1 and rule 3 are gain() of gain_place_p1.py, unchanged, on the composed rows (a standing board differs by
    exactly 0; the tool stops if one does not). Rule 2 is gain()'s rule 2 restricted to the changed boards: only a
    changed board can become clean or unclean (on a standing board both sides are the same rows; read over all
    boards, every standing board that flips between the reference's own runs would count as lost).
  - A fall beyond the bound makes rule 3 not hold and is final: every board has as many rows a side as the
    reference has runs, which is the confirmation; no board is routed again for its score.
  - The guard (new_failures() of gain_place_v2_e7.py: a P0 failure, or a T0 or T1 failure the reference does not
    show on that board in every one of its runs) is read on the FRESH rows of the changed boards only. An error
    row among them is a guard failure too. Companion rows are never the candidate's rows.
  - An empty changed list: nothing is routed and no candidate row is read; line_gain is no (no board changed).
  - No own noise floor: composed rows cannot show one.
FULL ("check": null): the candidate has a row on every board in each run; the same rules over all boards, the
guard on every row, and the candidate's own floor by the noise tool's arithmetic (own_floor() of
gain_place_v2_e7.py). This is the reading of the 3 full runs when the composed way is dropped.

CONFIG keys (paths relative to --root, default the repository): suite, suite_file, suite_sha256, n, pin, noise,
floor_check_key (default champion_grid), reference {id, kind "line_best" or "bar", file, runs}, candidate {id,
commit, runs, source (default placer), cmd (optional, the whole list)}, check, changed_sha256 (composed mode: the
hash written before any route), plan, records ({run: recorder file} or "none: <why>"), rules {text, record}, vs,
out, task. Exit 0 = a word is written or --check is same, 1 = differs or already hashed, 2 = a stop, 3 = drift miss.
"""
import argparse
import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ME = "scoreboard/tools/gain_composed_e7.py"
EVALUATOR, SCORER = "e7", "p1"
NO_WORD = ("NO WORD from composed rows: a companion misses the drift check. The composed rows are informational; "
           "the 3 full runs alone give the word (CONDITION B).")


def _tool(name: str):
    spec = importlib.util.spec_from_file_location(f"_gain_composed_{name}", Path(__file__).resolve().parent / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


V2 = _tool("gain_place_v2_e7")   # new_failures, waves_problems, own_floor (pure); its G is gain_place_p1
PC = _tool("placed_check")       # the hashes and the word of the check, the same definition on fresh folders
G = V2.G
Stop, EPS, r6 = G.Stop, G.EPS, G.r6


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sd(xs: list) -> float:
    """Sample standard deviation (the noise tools' spread); 0 for one value."""
    if len(xs) < 2:
        return 0.0
    m = G.mean(xs)
    return (sum((x - m) ** 2 for x in xs) / (len(xs) - 1)) ** 0.5


def fix_rules(root: Path, cfg: dict) -> int:
    text, rec = root / cfg["rules"]["text"], root / cfg["rules"]["record"]
    if rec.exists():
        print(json.dumps({"error": f"{rec} exists: the RULES text is hashed once", "written": False}))
        return 1
    out = {"file": cfg["rules"]["text"], "time": time.strftime("%Y-%m-%d %H:%M:%S"), "sha256": sha(text.read_bytes())}
    rec.write_text(json.dumps(out) + "\n")
    print(json.dumps(dict(out, written=str(rec))))
    return 0


def rules_fixed(root: Path, cfg: dict) -> dict:
    rec_p = root / cfg["rules"]["record"]
    if not rec_p.is_file():
        raise Stop("the RULES text is not hashed yet (--rules): no row is read")
    rec = G.jl(rec_p)
    if rec.get("sha256") != sha((root / cfg["rules"]["text"]).read_bytes()):
        raise Stop("the RULES text is not the text whose sha256 was recorded")
    return rec


def read_rows(root: Path, suite: str, run: str, pin: str, suite_sha: str):
    """One run's stored rows after the row checks: ({board: row}, meta key, sha256 of rows.jsonl, folder)."""
    d = root / "runs/eval" / run / suite
    raw = (d / "rows.jsonl").read_bytes()
    out = {}
    for x in raw.decode().splitlines():
        if x.strip():
            r = json.loads(x)
            if r["board"] in out:
                raise Stop(f"{run}: board twice: {r['board']}")
            if (r.get("scorer"), r.get("evaluator"), (r.get("inner_router") or {}).get("commit")) != (SCORER, EVALUATOR, pin):
                raise Stop(f"{run}: {r['board']}: scorer, evaluator or inner router")
            out[r["board"]] = r
    key = G.jl(d / "meta.json")["key"]
    if (key.get("scorer") != SCORER or (key.get("inner_router") or {}).get("commit") != pin
            or key.get("manifest_sha256") != suite_sha):
        raise Stop(f"{run}: meta scorer, inner router or suite")
    return out, key, sha(raw), d


def reference(root: Path, cfg: dict, ids: list, suite_sha: str):
    """The comparison side from its published record: (rows by run, bar, spread, runs)."""
    ref = cfg["reference"]
    pub_file = G.jl(root / ref["file"])
    if ref["kind"] not in ("line_best", "bar"):
        raise Stop("reference kind is line_best or bar")
    pub = pub_file["line_best"] if ref["kind"] == "line_best" else pub_file
    if pub_file.get("suite_sha256") != suite_sha:
        raise Stop("the reference's published file names another suite file")
    if [e["id"] for e in pub["runs"]] != ref["runs"]:
        raise Stop("the reference's published runs are not the config's")
    rows = []
    for e in pub["runs"]:
        rs, _, s, _ = read_rows(root, cfg["suite"], e["id"], cfg["pin"], suite_sha)
        if s != e["rows_sha256"] or sorted(rs) != sorted(ids):
            raise Stop(f"{e['id']}: rows.jsonl is not the published file, or its ids are not the suite's")
        rows.append(rs)
    bar, spread = {}, {}
    for b in ids:
        t = [G.t2(x[b]) for x in rows]
        bar[b] = {"T2": G.mean(t), "T2_by_run": [r6(x) for x in t], "clean_by_run": [G.clean(x[b]) for x in rows]}
        p = pub["boards"][b]
        spread[b] = p["T2_spread"] if "T2_spread" in p else sd(t)
        if (("T2_by_run" in p and p["T2_by_run"] != bar[b]["T2_by_run"]) or abs(spread[b] - sd(t)) > 1e-6
                or ("clean_by_run" in p and p["clean_by_run"] != bar[b]["clean_by_run"])):
            raise Stop(f"{b}: the reference's published values are not what its rows give")
    return rows, bar, spread, [{"id": e["id"], "rows_sha256": e["rows_sha256"]} for e in pub["runs"]]


def read_check(root: Path, cfg: dict, suite_sha: str, ids: list):
    """placed_check.py's file and the changed list it wrote, tied to the hash the config names."""
    p = root / cfg["check"]
    raw = p.read_bytes()
    chk = json.loads(raw)
    if chk["manifest_sha256"] != suite_sha or sorted(chk["boards"]) != sorted(ids):
        raise Stop("the check file is not of this suite")
    words = {b: chk["boards"][b]["word"] for b in ids}
    if set(words.values()) - {"STANDS", "CHANGED"}:
        raise Stop("the check file holds a word that is neither STANDS nor CHANGED")
    changed = sorted(b for b in ids if words[b] == "CHANGED")
    lst = p.with_suffix(".changed.txt").read_bytes()
    if changed != chk["changed"] or lst != PC.changed_bytes(changed) or sha(lst) != chk["changed_sha256"]:
        raise Stop("the changed list is not what the check file's words give")
    if cfg.get("changed_sha256") != chk["changed_sha256"]:
        raise Stop("the config's changed_sha256 (the hash written before any route) is not the check file's")
    if chk["composed_way"] != "open":
        raise Stop(f"the composed way is {chk['composed_way']}: the word is read from full runs (\"check\": null)")
    return chk, changed, sha(raw)


def key_problem(key: dict, cand: dict):
    if key.get("source") != cand.get("source", "placer"):
        return "source"
    if not str(key.get("commit", "")).startswith(cand["commit"]):
        return "commit"
    if cand.get("cmd") is not None and key.get("cmd") != cand["cmd"]:
        return "command"
    return None


def candidate_rows(root: Path, cfg: dict, suite_sha: str, boards: list):
    """The candidate's rows by run; each run must hold exactly `boards`."""
    cand, rows, meta = cfg["candidate"], [], []
    for run in cand["runs"]:
        rs, key, s, d = read_rows(root, cfg["suite"], run, cfg["pin"], suite_sha)
        if sorted(rs) != sorted(boards):
            raise Stop(f"{run}: its rows are not exactly the {len(boards)} boards this reading needs")
        why = key_problem(key, cand)
        if why:
            raise Stop(f"{run}: the run's key is not the candidate's ({why})")
        rows.append(rs)
        meta.append({"id": run, "rows_sha256": s, "dir": str(d)})
    recs = cfg.get("records")
    if isinstance(recs, dict):
        probs = [x for run in cand["runs"] for x in V2.waves_problems(run, G.jl(root / recs[run]))]
        if probs:
            raise Stop("a wave does not count: " + "; ".join(probs))
    elif not (isinstance(recs, str) and recs.startswith("none:")):
        raise Stop("config: records maps each candidate run to its recorder file, or says 'none: <why>'")
    return rows, meta


def drift(companions: list, ref: list, fresh: list, spread: dict, check_boards: dict, dirs: list) -> dict:
    """CONDITION B's check on the companions alone. It reads no row of a changed board."""
    table, miss = [], []
    for b in companions:
        st, fr = [G.t2(r[b]) for r in ref], [G.t2(r[b]) for r in fresh]
        bound = max(0.03, 3 * spread[b])
        d = G.mean(fr) - G.mean(st)
        sides = [dict(check_boards[b]["sides"][0], label="the check")]
        sides += [PC.side_hashes(Path(x), b, f"fresh run {i + 1}", True) for i, x in enumerate(dirs)]
        why = PC.word(sides)[1]
        why += [f"fresh run {i + 1}: the row's placed sha256 is not the check's" for i, r in enumerate(fresh)
                if (r[b].get("sha256") or {}).get("placed") != sides[0]["placed"]]
        inside = abs(d) <= bound + EPS   # "within": a difference equal to the bound is inside
        table.append({"board": b, "stored_T2_by_run": [r6(x) for x in st], "fresh_T2_by_run": [r6(x) for x in fr],
                      "stored_mean_T2": r6(G.mean(st)), "fresh_mean_T2": r6(G.mean(fr)), "diff": r6(d),
                      "bound": r6(bound), "inside_bound": inside, "placed_as_in_the_check": not why,
                      "hash_reasons": why, "ok": inside and not why})
        if not table[-1]["ok"]:
            miss.append(b)
    return {"ok": not miss, "companions": len(companions), "miss": miss, "table": table,
            "witnessed": bool(companions)}


def compose(ids: list, changed: list, ref: list, fresh: list) -> list:
    """Composed run i = the reference's row of its run i on a standing board, the fresh row of run i on a changed one."""
    ch = set(changed)
    return [{b: (fresh[i][b] if b in ch else ref[i][b]) for b in ids} for i in range(len(ref))]


def error_rows(rows: list, boards: list) -> list:
    out = []
    for i, run in enumerate(rows):
        for b in boards:
            r = run[b]
            t = r.get("tiers") or {}
            if r.get("scorer_error") or (t.get("detail") or {}).get("error") or (r.get("P0_ok") and not t):
                out.append(f"run {i + 1}: {b}")
    return out


def decide(r1: dict, r2: dict, r3: dict, nf: dict, err: list, who: str, vs: str) -> dict:
    """The word from the three rules and the guard's findings. Pure. `who` names the rows the guard read."""
    first = r2["clean_on_candidate_3_of_3_not_on_bar_in_any_run"]
    lost = r2["clean_on_bar_in_any_run_not_on_candidate_3_of_3"]
    up, fall = r3["up_boards"], r3["fall_beyond_bound"]
    h1, h2, h3 = bool(r1["holds"]), len(first) >= 2 and not lost, bool(up) and not fall
    hold = [k for k, v in (("rule 1", h1), ("rule 2", h2), ("rule 3", h3)) if v]
    nums = (f"rule 1: mean T2 {r1['rise']:+.6f} against {r1['threshold']:.6f}; rule 2: {len(first)} boards newly "
            f"clean, {len(lost)} lost; rule 3: {len(up)} boards up by .10 or more, {len(fall)} beyond the fall bound")
    if nf["P0"]:
        lg = {"verdict": "no", "rule": f"guard: a P0 failure on {who} (program.md: never a gain)"}
    elif nf["new_T0"] or nf["new_T1"]:
        lg = {"verdict": "no", "rule": f"guard: a new T0 or T1 failure on {who} (program.md: never a gain)"}
    elif err:
        lg = {"verdict": "no", "rule": f"guard: an error row on {who}"}
    elif hold:
        lg = {"verdict": "yes", "rule": " and ".join(hold) + f" ({nums})"}
    else:
        lg = {"verdict": "no", "rule": f"no gain rule holds ({nums})"}
    lg["vs"] = vs
    return {"line_gain": lg, "rules_that_hold": hold, "rule1_holds": h1, "rule2_holds": h2, "rule3_holds": h3}


def build(root: Path, cfg: dict) -> dict:
    fixed = rules_fixed(root, cfg)   # before any row is read
    suite_raw = (root / cfg["suite_file"]).read_bytes()
    ids, suite_sha = json.loads(suite_raw)["ids"], sha(suite_raw)
    if suite_sha != cfg["suite_sha256"] or len(ids) != cfg["n"]:
        raise Stop("the suite file is not the one the config names")
    noise = G.jl(root / cfg["noise"])
    floor = noise["groups"]["real"]["noise_floor"]
    if noise.get("suite_sha256") != suite_sha or floor != noise["floors"][cfg.get("floor_check_key", "champion_grid")]:
        raise Stop("noise file: another suite file, or its two floors differ")
    ref, bar, spread, ref_runs = reference(root, cfg, ids, suite_sha)
    cand = cfg["candidate"]
    who = {"generated_by": ME, "task": cfg.get("task"), "suite": cfg["suite"], "suite_sha256": suite_sha, "n": len(ids),
           "evaluator": EVALUATOR, "scorer": SCORER, "inner_router": cfg["pin"], "rules": fixed,
           "reference": {"id": cfg["reference"]["id"], "kind": cfg["reference"]["kind"],
                         "file": cfg["reference"]["file"], "runs": ref_runs},
           "candidate": {"id": cand["id"], "commit": cand["commit"]}}

    if cfg.get("check") is None:   # FULL: the candidate's own rows on every board
        rows, meta = candidate_rows(root, cfg, suite_sha, ids)
        res = G.gain(ids, bar, spread, rows, floor)
        nf, err = V2.new_failures(ids, ref, rows), error_rows(rows, ids)
        _, gb, f2, ratio = V2.own_floor(ids, rows, floor)
        dec = decide(res["rule1"], res["rule2"], res["rule3"], nf, err, f"a row of {cand['id']}", cfg["vs"])
        return dict(who, mode="full", floor=floor, candidate_runs=meta, rule1=res["rule1"], rule2=res["rule2"],
                    rule3=res["rule3"], guard=dict(nf, error_rows=err), own_floor={"floor": f2, "ratio": ratio, "group": gb},
                    per_board=res["per_board"], **dec)

    chk, changed, chk_sha = read_check(root, cfg, suite_sha, ids)
    who.update(mode="composed", check={"file": cfg["check"], "sha256": chk_sha, "stands": len(ids) - len(changed),
                                       "changed": changed, "changed_sha256": chk["changed_sha256"]})
    if not changed:
        lg = {"verdict": "no", "vs": cfg["vs"],
              "rule": (f"no board changed: by the check all {len(ids)} placed boards are the reference's, every "
                       "composed row is the reference's own row and every difference is exactly 0, so no gain rule "
                       "can hold; nothing is routed and no candidate row is read")}
        return dict(who, floor=floor, changed=[], waves=[], companions=[], candidate_runs=[],
                    drift={"ok": True, "companions": 0, "miss": [], "table": [], "witnessed": False,
                           "note": "no wave is routed, so there is no companion and no drift to witness"},
                    line_gain=lg, rules_that_hold=[], composed_note="every number of the candidate is the reference's")

    waves = G.jl(root / cfg["plan"])["waves"]
    wave_of = {b: k for k, w in waves.items() for b in w}
    if any(b not in wave_of for b in changed):
        raise Stop("a changed board is in no wave of the plan")
    ks = sorted({wave_of[b] for b in changed}, key=lambda k: (len(k), k))
    wave_boards = [b for k in ks for b in waves[k]]
    companions = [b for b in wave_boards if b not in changed]
    if len(cand["runs"]) != len(ref):
        raise Stop("composed run i needs one fresh run for each of the reference's runs")
    fresh, meta = candidate_rows(root, cfg, suite_sha, wave_boards)
    who.update(changed=changed, waves=ks, companions=companions, candidate_runs=meta)

    # CONDITION B: the drift check FIRST. Nothing below this block runs when a companion misses.
    dr = drift(companions, ref, fresh, spread, chk["boards"], [m["dir"] for m in meta])
    if not dr["ok"]:
        return dict(who, drift=dr, word=NO_WORD)

    comp = compose(ids, changed, ref, fresh)
    res = G.gain(ids, bar, spread, comp, floor)
    if [b for b in ids if b not in changed and abs(res["per_board"][b]["diff"]) > EPS]:
        raise Stop("tool error: a standing board's composed difference is not 0")
    r2 = G.gain(ids, bar, spread, comp, floor, only=set(changed))["rule2"]
    fresh_ch = [{b: r[b] for b in changed} for r in fresh]
    nf, err = V2.new_failures(changed, ref, fresh_ch), error_rows(fresh_ch, changed)
    dec = decide(res["rule1"], r2, res["rule3"], nf, err, f"a fresh row of {cand['id']}", cfg["vs"])
    flips = [b for b in ids if b not in changed and any(bar[b]["clean_by_run"]) and not all(bar[b]["clean_by_run"])]
    changed_placed = {}
    for b in changed:   # informational: is each fresh run's placed board the first pass's?
        sides = [dict(chk["boards"][b]["sides"][0], label="the check's first pass")]
        if sides[0]["placed"] is not None:
            sides += [PC.side_hashes(Path(m["dir"]), b, f"fresh run {i + 1}", True) for i, m in enumerate(meta)]
        changed_placed[b] = PC.word(sides)[1]
    return dict(who, floor=floor, drift=dr, rule1=res["rule1"], rule2_changed_boards_only=r2, rule3=res["rule3"],
                guard_on_fresh_rows_of_changed_boards=dict(nf, error_rows=err),
                standing_flip_boards_not_read_by_rule2=flips, per_board=res["per_board"],
                changed_boards_fresh_placed_differs_from_first_pass=changed_placed,
                composed_rows_sha256=[sha(json.dumps([c[b] for b in ids], sort_keys=True).encode()) for c in comp],
                own_floor=None, composed_note=("composed: on the standing boards every number of the candidate is "
                                               "the reference's; no run of the candidate exists on them"), **dec)


def summary(rep: dict) -> dict:
    if "word" in rep:   # drift miss: the drift table and no Gain-rule number
        return {"mode": rep["mode"], "candidate": rep["candidate"]["id"], "drift": rep["drift"], "word": rep["word"]}
    out = {"mode": rep["mode"], "candidate": rep["candidate"]["id"], "reference": rep["reference"]["id"], "n": rep["n"],
           "changed": rep.get("changed"), "companions": rep.get("companions"), "line_gain": rep["line_gain"],
           "rules_that_hold": rep["rules_that_hold"]}
    if "rule1" in rep:
        r1, r3 = rep["rule1"], rep["rule3"]
        r2 = rep.get("rule2_changed_boards_only") or rep.get("rule2")
        g = rep.get("guard_on_fresh_rows_of_changed_boards") or rep.get("guard")
        out.update(drift_ok=(rep.get("drift") or {}).get("ok"), drift_miss=(rep.get("drift") or {}).get("miss"),
                   rule1={k: r1[k] for k in ("holds", "rise", "threshold", "bar_mean_T2", "candidate_mean_T2")},
                   rule2={"newly_clean": r2["clean_on_candidate_3_of_3_not_on_bar_in_any_run"],
                          "lost": r2["clean_on_bar_in_any_run_not_on_candidate_3_of_3"]},
                   rule3={"up": r3["up_boards"], "fall_beyond_bound": r3["fall_beyond_bound"]},
                   guard={k: len(v) for k, v in g.items()})
    return out


def main(argv: list) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--root")
    ap.add_argument("--rules", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    root = Path(a.root) if a.root else ROOT
    try:
        cfg = G.jl(a.config)
        if a.rules:
            return fix_rules(root, cfg)
        rep = build(root, cfg)
        out = root / cfg["out"]
    except (Stop, PC.Stop, FileNotFoundError, KeyError, json.JSONDecodeError) as e:
        print(json.dumps({"error": f"stop: {type(e).__name__}: {e}", "written": False}))
        return 2
    text = json.dumps(rep, indent=1) + "\n"
    rc = 3 if "word" in rep else 0
    if a.check or out.exists():
        same = out.is_file() and out.read_text() == text
        print(json.dumps(dict(summary(rep), check="same" if same else "DIFFERS", written=False)))
        return rc if same else 1
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    print(json.dumps(dict(summary(rep), written=str(out))))
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
