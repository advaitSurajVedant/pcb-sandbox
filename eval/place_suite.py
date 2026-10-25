"""The end-to-end score (eval.e2e) over a placement suite manifest. Placement scorer p1 (eval/PROTOCOL.md section
11): a row counts as p1 only when it was scored from the eval/ tree of the p1 release commit (eval/RELEASES).

  human baseline (the reference placement, routed by the pinned inner router):
    uv run python -m eval.place_suite human-place-v1 --source reference --jobs 4 --cpus 8-15,24-31
  grid packing (eval.grid_pack: the free parts in rows inside the outline, reference order; the floor). A board
  whose rows do not fit is a P0 failure, counted in the summary, not skipped:
    uv run python -m eval.place_suite grid-place-v1 --source grid --jobs 4 --cpus 8-15,24-31
  a candidate placer, run from a git archive of its commit:
    uv run python -m eval.place_suite placement@v1 --source placer --commit <sha> --jobs 4 --cpus 8-15,24-31 \
        --cmd "uv run python -m router.place.placer INPUT.kicad_pcb FIXED.json OUT.kicad_pcb --budget-s 300"

Boards: <root>/<id>/{input.kicad_pcb, input.kicad_pro, fixed.json, reference.kicad_pcb, reference.kicad_pro}, ids
from the suite file (default eval/suites/place-v1.json: its kept boards; root data/boards/placement); a board file
whose sha256 is not the suite file's stops the run before any board is scored. A board with no free part is
skipped and listed. Placer source: INPUT.kicad_pcb, FIXED.json and OUT.kicad_pcb in --cmd are replaced by copies in
the board's work directory; the command runs in the tree of --commit (eval.e2e.tree) under a wall cap; a placer
that exits non-zero, hits the cap or writes no board is a P0 failure.
Another inner-router pin (pin release pin34, eval/PROTOCOL.md section 11 "Pin move"): --pin-spec FILE, a JSON
object with exactly e2e.PIN_KEYS, replaces the whole default pin (e.g. v34's command with its switches); the
default (e2e.INNER_ROUTER) stays v21 and the four pin switches below may not be combined with it.
Rows: runs/eval/<run id>/<suite>/rows.jsonl, one line per board; a board that has a row is skipped, so a rerun
resumes (meta.json must match: same source, commit, command and inner-router pin). Work files, the routed board and
the KiCad DRC JSONs: runs/eval/<run id>/<suite>/<board>/. Prints one JSON summary line.
--jobs N scores N boards at a time; --cpus pins the run, and with N > 1 each worker gets its own physical cores.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import queue
import shlex
import shutil
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import budget, e2e, grid_pack

SOURCES = ("reference", "grid", "placer")
ROOT = e2e.ROOT
OUT = ROOT / "runs" / "eval"
MANIFEST = ROOT / "eval" / "suites" / "place-v1.json"  # built by eval.make_place_v1 from data/manifests/
BOARDS = ROOT / "data" / "boards" / "placement"
PLACER_CAP_S = 300.0  # docs/PCB_END_TO_END.md section 2: a placer followed by the router gets 300 s each
TOKENS = {"INPUT.kicad_pcb": "input", "FIXED.json": "fixed", "OUT.kicad_pcb": "output",
          "{input}": "input", "{fixed}": "fixed", "{output}": "output"}


def parse_cpus(text: str | None) -> list[int]:
    out: set[int] = set()
    for part in (text or "").split(","):
        if "-" in part:
            a, b = part.split("-")
            out.update(range(int(a), int(b) + 1))
        elif part.strip():
            out.add(int(part))
    return sorted(out)


def cpu_groups(cpus: list[int], n: int, siblings=None) -> list[set[int]]:
    """Split cpus into n groups of whole physical cores (hyperthreads of a core stay together)."""
    def default(c: int) -> str:
        try:
            return Path(f"/sys/devices/system/cpu/cpu{c}/topology/thread_siblings_list").read_text().strip()
        except OSError:
            return str(c)

    cores: dict[str, list[int]] = {}
    for c in cpus:
        cores.setdefault((siblings or default)(c), []).append(c)
    order = sorted(cores.values(), key=min)
    n = max(1, min(n, len(order)))
    groups: list[set[int]] = [set() for _ in range(n)]
    for i, core in enumerate(order):
        groups[i * n // len(order)].update(core)
    return groups


def place(src: Path, work: Path, tree_dir: Path, template: list[str], cap_s: float) -> dict:
    """Run the placer command on copies of the board's input and fixed.json.
    {"status": "ok" | "exit N" | "timeout" | "no board", "wall_s", "placed": Path or None}."""
    pdir = work / "place"
    shutil.rmtree(pdir, ignore_errors=True)
    pdir.mkdir(parents=True)
    paths = {"input": e2e.copy_board(src / "input.kicad_pcb", pdir / "input.kicad_pcb"),
             "fixed": pdir / "fixed.json", "output": pdir / "placed.kicad_pcb"}
    shutil.copyfile(src / "fixed.json", paths["fixed"])
    cmd = [str(paths[TOKENS[a]]) if a in TOKENS else a for a in template]
    status, wall = e2e.run_command(cmd, tree_dir, cap_s, pdir / "placer.log")
    out = paths["output"]
    if status == "ok" and not out.is_file():
        status = "no board"
    if status == "ok":
        for ext in e2e.CARRY_EXTS:  # a placer writes the board; the rules (and e8's neck file) stay the input's
            if paths["input"].with_suffix(ext).exists() and not out.with_suffix(ext).exists():
                shutil.copyfile(paths["input"].with_suffix(ext), out.with_suffix(ext))
    return {"status": status, "wall_s": round(wall, 3), "placed": out if status == "ok" else None}


def grid_place(src: Path, work: Path, tree_dir=None, template=None, cap_s: float = grid_pack.CAP_S) -> dict:
    """The grid-packing baseline (eval.grid_pack) on copies of the board's input and fixed.json; same result keys
    as place(). Rows that do not fit give status "no fit: ..." and no board, which the row counts as a P0 failure.
    The placed board gets the input's project files: the rules stay the input's."""
    pdir = work / "place"
    shutil.rmtree(pdir, ignore_errors=True)
    pdir.mkdir(parents=True)
    inp = e2e.copy_board(src / "input.kicad_pcb", pdir / "input.kicad_pcb")
    shutil.copyfile(src / "fixed.json", pdir / "fixed.json")
    r = grid_pack.pack(inp, pdir / "fixed.json", pdir / "placed.kicad_pcb", timeout=cap_s)
    (pdir / "grid_pack.json").write_text(json.dumps({k: (str(v) if isinstance(v, Path) else v) for k, v in r.items()}))
    status, det = r["status"], r["detail"]
    if status == "ok":
        for ext in e2e.CARRY_EXTS:
            if inp.with_suffix(ext).exists():
                shutil.copyfile(inp.with_suffix(ext), r["placed"].with_suffix(ext))
    elif status == "no fit":
        status = f"no fit: {det.get('error')} ({det.get('placed')} of {det.get('free', '?')} free parts placed)"
    elif status == "error":
        status = f"error: {str(det.get('error'))[:150]}"
    return {"status": status, "wall_s": r["wall_s"], "placed": r["placed"]}


def sha256(path) -> str | None:
    p = Path(path)
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None


def changed_files(man: dict, boards_root, ids) -> list[str]:
    """Files of the given boards whose sha256 is not the suite file's (boards[].sha256); [] when it names none."""
    want = {b["id"]: b.get("sha256") or {} for b in man.get("boards", [])}
    return sorted(f"{bid}/{name}" for bid in ids for name, h in want.get(bid, {}).items()
                  if sha256(Path(boards_root) / bid / name) != h)


def one_board(bid: str, cfg: dict, score_fn=None, place_fn=None) -> dict:
    src, work = Path(cfg["boards_root"]) / bid, Path(cfg["out"]) / bid
    work.mkdir(parents=True, exist_ok=True)
    if cfg.get("w1") and not (src / "input.necks.json").is_file():  # never scored with the neck check off
        raise ValueError(f"{bid}: a w1 board without its neck file")
    if cfg.get("rs") and not (src / "input.designer.json").is_file():  # e9: never scored without its designer list
        raise ValueError(f"{bid}: a rule-set board without its designer list")
    if cfg.get("rs") and not (src / "input.required.json").is_file():  # e9 (pcb-h325): nor without its required list
        raise ValueError(f"{bid}: a rule-set board without its required list")
    row: dict = {"board": bid, "source": cfg["source"], "placer": None}
    bb = (budget.for_input(src / "input.kicad_pcb") if cfg.get("hidden_budget") and budget.live()
          else budget.for_board(str(cfg.get("suite")), bid))  # e13: the board's own time (placer and router get route_s each)
    pin = {**cfg["pin"], "budget_s": bb["route_s"]} if bb else cfg["pin"]
    if bb:
        row["budget_s"] = {"route_s": bb["route_s"], "place_route_s": bb["place_route_s"], "required": bb["required"]}
    void = None
    if cfg["source"] == "reference":
        placed = src / "reference.kicad_pcb"
    else:
        grid = cfg["source"] == "grid"
        tree_dir = Path(cfg["placer_tree"]) if cfg["placer_tree"] else None
        cap = bb["route_s"] if bb else cfg["placer_cap_s"]
        pl = (place_fn or (grid_place if grid else place))(src, work, tree_dir, cfg["cmd"], cap)
        placed = pl["placed"]
        if (cfg.get("w1") or cfg.get("rs")) and placed:  # e8 w1 and e9 rs suites: the input's rule files win (R16)
            e2e.input_rules(src / "input.kicad_pcb", Path(placed))
        row["placer"] = {"status": pl["status"], "wall_s": pl["wall_s"]}
        void = None if placed else f"{'grid packing' if grid else 'placer'} {pl['status']}"
    try:
        row.update((score_fn or e2e.score)(src / "input.kicad_pcb", src / "fixed.json", placed, work,
                                           pin=pin, void_reason=void))
    except Exception as e:  # noqa: BLE001  a scorer error is a row, not a lost run; it never counts as a pass
        row.update({"P0_ok": False, "P0_reasons": [f"scorer error: {type(e).__name__}: {e}"[:300]], "router": None,
                    "tiers": e2e.void_tiers(["error", "T0"], None, error=f"{type(e).__name__}: {e}"[:300]),
                    "scorer_error": True})
    row["sha256"] = {"input": sha256(src / "input.kicad_pcb"), "placed": sha256(placed) if placed else None,
                     "routed": sha256(work / "routed.kicad_pcb")}
    return row


def summarize(rows: list[dict]) -> dict:
    n = len(rows)
    t = [r["tiers"] for r in rows]
    return {"n": n, "P0_fails": sum(not r["P0_ok"] for r in rows),
            "T0_fails": sum(x["T0_integrity_ok"] is not True for x in t),
            "T1_above_0": sum((x["T1_shorts"] or 0) > 0 for x in t),
            "mean_T2": round(sum((x["T2_legal_completion"] or 0.0) for x in t) / n, 6) if n else None,
            "clean": sum(bool(r["P0_ok"] and x["clean_pass"]) for r, x in zip(rows, t)),
            # a placer (or the grid packing) that gave no board: these rows are P0 failures, counted above
            "placer_failed": sorted(r["board"] for r in rows if r.get("placer") and r["placer"].get("status") != "ok"),
            "router_failed": sorted(r["board"] for r in rows if r["P0_ok"] and (r.get("router") or {}).get("status") != "ok"),
            "censored": sorted(r["board"] for r in rows if (r.get("router") or {}).get("status") == "timeout"),
            "scorer_errors": sorted(r["board"] for r in rows if r.get("scorer_error"))}


def read_rows(path: Path) -> list[dict]:
    return [json.loads(ln) for ln in path.read_text().splitlines() if ln.strip()] if path.exists() else []


def run(run_id: str, source: str, manifest=MANIFEST, boards_root=BOARDS, commit: str | None = None,
        cmd: list[str] | None = None, placer_cap_s: float = PLACER_CAP_S, pin: dict | None = None, boards=None,
        jobs: int = 1, cpus: list[int] | None = None, out_root=None, score_fn=None, place_fn=None, w1_root=None) -> dict:
    man = json.loads(Path(manifest).read_text())
    if man.get("form") == "rs":  # e9: old boards + each board's rule set and designer list, built under runs/
        from . import rs_cases

        man, boards_root = rs_cases.place_view(manifest, boards_root, w1_root)
    elif "successor_of" in man:  # a w1 suite (e8, rule 4C): old boards + w1 rule and neck files, built under runs/
        from . import w1_cases

        man, boards_root = w1_cases.place_view(manifest, boards_root, w1_root)
    suite = man.get("name") or Path(manifest).stem
    free = {b["id"]: b.get("free") for b in man.get("boards", [])}
    ids = [b for b in man["ids"] if boards is None or b in boards]
    unknown = sorted(set(boards or []) - set(man["ids"]))
    if unknown:
        raise ValueError(f"boards not in {suite}: {unknown}")
    skipped = [b for b in ids if free.get(b) == 0]  # nothing to place
    ids = [b for b in ids if b not in skipped]
    bad = changed_files(man, boards_root, ids)
    if bad:
        raise ValueError(f"{suite}: {len(bad)} board files differ from the suite file's sha256, e.g. {bad[:3]}")
    if source not in SOURCES or (source == "placer" and not (commit and cmd)):
        raise ValueError("source is reference, grid, or placer with a commit and a command")
    if source != "placer":
        commit = cmd = None
    pin = {**e2e.INNER_ROUTER, **(pin or {})}
    out = Path(out_root or OUT) / run_id / suite
    out.mkdir(parents=True, exist_ok=True)
    key = {"suite": suite, "manifest_sha256": sha256(manifest), "source": source, "commit": commit, "cmd": cmd,
           "placer_cap_s": placer_cap_s if source == "placer" else None,
           "inner_router": {k: pin[k] for k in e2e.PIN_KEYS}, "scorer": e2e.SCORER}
    if source == "grid":  # the baseline's definition is part of the run's identity
        key.update(placer_cap_s=placer_cap_s, grid=grid_pack.PARAMS)
    meta_p, rows_p = out / "meta.json", out / "rows.jsonl"
    if meta_p.exists():
        old = json.loads(meta_p.read_text())["key"]
        if old != json.loads(json.dumps(key)):
            raise ValueError(f"{meta_p} is another run (source, commit, command, pin or manifest differ): new id needed")
    else:
        meta_p.write_text(json.dumps({"key": key, "id": run_id, "started": time.strftime("%Y-%m-%dT%H:%M:%S"),
                                      "cpus": cpus, "jobs": jobs}, indent=1))
    done = {r["board"] for r in read_rows(rows_p)}
    todo = [b for b in ids if b not in done]
    cfg = {"suite": suite, "source": source, "boards_root": str(boards_root), "out": str(out), "pin": pin, "cmd": cmd,
           "placer_cap_s": placer_cap_s, "placer_tree": None, "w1": bool(man.get("w1")), "rs": bool(man.get("rs"))}
    if cpus:
        os.sched_setaffinity(0, set(cpus) & os.sched_getaffinity(0) or os.sched_getaffinity(0))
    if todo and source == "placer" and place_fn is None:
        assert commit is not None
        d = e2e.tree(commit)
        e2e.warm_tree(d)
        cfg["placer_tree"] = str(d)
    if todo and score_fn is None:  # build and warm the router's tree before any board's clock starts
        e2e.warm_tree(e2e.tree(pin["commit"], pin.get("eval_commit")))
    lock = threading.Lock()
    groups: queue.Queue = queue.Queue()
    for g in (cpu_groups(sorted(os.sched_getaffinity(0)), jobs) if cpus and jobs > 1 else []):
        groups.put(g)

    def init():  # a thread's affinity is its own on Linux; the commands it starts inherit it
        if not groups.empty():
            os.sched_setaffinity(0, groups.get())

    def work(bid: str):
        row = one_board(bid, cfg, score_fn, place_fn)
        row["affinity"] = sorted(os.sched_getaffinity(0))
        row["load"] = [round(x, 2) for x in os.getloadavg()]
        with lock, open(rows_p, "a") as f:
            f.write(json.dumps(row) + "\n")

    with ThreadPoolExecutor(max_workers=max(1, jobs), initializer=init) as ex:
        list(ex.map(work, todo))
    rows = [r for r in read_rows(rows_p) if r["board"] in ids]
    summary = {"id": run_id, "suite": suite, "source": source, **summarize(rows), "scored_now": len(todo),
               "skipped_no_free_part": skipped, "rows": str(rows_p.relative_to(ROOT)) if rows_p.is_relative_to(ROOT)
               else str(rows_p)}
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    return summary


_HEX = set("0123456789abcdef")


def load_pin_spec(path) -> dict:
    """An opt-in inner-router pin read whole from a JSON file (pin release pin34; the lead's ruling option b, REVIEW
    c20261016-164638): exactly e2e.PIN_KEYS; commit and eval_commit hex ids of 7 to 40 digits; budget_s > 0; seed an
    int; command a list of strings naming {input} and {output}. ValueError on anything else."""
    p = json.loads(Path(path).read_text())
    if not isinstance(p, dict) or set(p) != set(e2e.PIN_KEYS):
        raise ValueError(f"pin spec {path}: keys must be exactly {list(e2e.PIN_KEYS)}")
    for k in ("commit", "eval_commit"):
        if not (isinstance(p[k], str) and 7 <= len(p[k]) <= 40 and set(p[k]) <= _HEX):
            raise ValueError(f"pin spec {path}: {k} is not a commit id")
    cmd = p["command"]
    if not (isinstance(cmd, list) and cmd and all(isinstance(x, str) for x in cmd)
            and "{input}" in cmd and "{output}" in cmd):
        raise ValueError(f"pin spec {path}: command must be a list of strings with {{input}} and {{output}}")
    if not isinstance(p["name"], str) or not p["name"] or isinstance(p["seed"], bool) or not isinstance(p["seed"], int):
        raise ValueError(f"pin spec {path}: name must be a string and seed an int")
    if isinstance(p["budget_s"], bool) or not isinstance(p["budget_s"], (int, float)) or p["budget_s"] <= 0:
        raise ValueError(f"pin spec {path}: budget_s must be a positive number")
    return {"name": p["name"], "commit": p["commit"], "eval_commit": p["eval_commit"],
            "budget_s": float(p["budget_s"]), "seed": p["seed"], "command": list(cmd)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="End-to-end score over a placement suite (e6 draft, informational).")
    ap.add_argument("run_id", help="runs/eval/<run_id>/<suite>/")
    ap.add_argument("--source", choices=SOURCES, required=True)
    ap.add_argument("--manifest", default=str(MANIFEST))
    ap.add_argument("--boards-root", default=str(BOARDS))
    ap.add_argument("--commit", help="placer source: the commit whose tree runs --cmd")
    ap.add_argument("--cmd", help="placer command with INPUT.kicad_pcb FIXED.json OUT.kicad_pcb")
    ap.add_argument("--placer-cap-s", type=float, default=PLACER_CAP_S)
    ap.add_argument("--router-commit", default=e2e.INNER_ROUTER["commit"])
    ap.add_argument("--eval-commit", default=e2e.INNER_ROUTER["eval_commit"])
    ap.add_argument("--budget-s", type=float, default=e2e.INNER_ROUTER["budget_s"])
    ap.add_argument("--seed", type=int, default=e2e.INNER_ROUTER["seed"])
    ap.add_argument("--boards", help="comma-separated board ids (default: the whole manifest)")
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--cpus", help="e.g. 8-15,24-31")
    ap.add_argument("--pin-spec", help="JSON file with the whole inner-router pin (exactly e2e.PIN_KEYS); replaces "
                                       "the default pin; not with --router-commit, --eval-commit, --budget-s, --seed")
    a = ap.parse_args(argv)
    if a.pin_spec:
        defaults = (e2e.INNER_ROUTER["commit"], e2e.INNER_ROUTER["eval_commit"], e2e.INNER_ROUTER["budget_s"],
                    e2e.INNER_ROUTER["seed"])
        if (a.router_commit, a.eval_commit, a.budget_s, a.seed) != defaults:
            ap.error("--pin-spec replaces the whole pin: leave --router-commit, --eval-commit, --budget-s, --seed out")
        try:
            pin = load_pin_spec(a.pin_spec)
        except (OSError, ValueError) as e:
            ap.error(str(e))
    else:
        pin = e2e.pin(a.router_commit, a.eval_commit, a.budget_s, a.seed)
    s = run(a.run_id, a.source, a.manifest, a.boards_root, a.commit, shlex.split(a.cmd) if a.cmd else None,
            a.placer_cap_s, pin, a.boards.split(",") if a.boards else None, a.jobs, parse_cpus(a.cpus) or None)
    print(json.dumps(s))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
