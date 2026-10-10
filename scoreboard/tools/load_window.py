#!/usr/bin/env python3
"""Which boards of a suite run were routed during a load window, from FILE TIMES ONLY (pcb-pfo, LOAD WINDOW).

Opens no file under the run directory: os.walk and os.lstat only. No row, summary or results file is read, so the
list can be made before the run's rows are published and cannot depend on a score.

Rule (the bead's text, fixed before any row existed):
  end(board)   = time of the newest file under the board's folder
  boards are ordered by end; start(board) = end of the board before it (first board: its own oldest file)
  window = yes if [start, end] and [window start, window end] share a moment (both ends inclusive)
Columns that never enter the flag:
  first        the board's own oldest file. start..first is the time after the previous board's last file and
               before this board's first: the evaluator scores the previous board then and writes nothing in a
               board folder. own_window = [first, end] overlaps the window; printed where it differs from window.
  order_ok     the time order equals the suite manifest's order (the "one board at a time" assumption).
A list is closed when a board that starts after the window's end exists: later boards cannot enter it. The list
is written once; a second call refuses to overwrite. --check recomputes it and compares with the stored file
(exit 1 if the window boards or their times differ), still from file times only.

Usage: uv run python scoreboard/tools/load_window.py --run-dir <run>/<suite> --suite eval/suites/<suite>.json
         --window 2026-10-10T03:15:00 2026-10-10T03:33:00 --out runs/referee/e5-aa/v21-window.json [--check]
Prints one JSON line.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

FMT = "%Y-%m-%dT%H:%M:%S"


def folder_times(folder: Path) -> tuple[float, float, int] | None:
    """(oldest, newest, count) of the regular files under folder, by lstat. None if it holds no file."""
    times: list[float] = []
    for base, _dirs, names in os.walk(folder):
        for name in names:
            times.append(os.lstat(os.path.join(base, name)).st_mtime)
    if not times:
        return None
    return min(times), max(times), len(times)


def overlaps(a0: float, a1: float, b0: float, b1: float) -> bool:
    return a0 <= b1 and a1 >= b0


def stamp(t: float) -> str:
    return datetime.fromtimestamp(int(t)).strftime(FMT)


def window_list(run_dir: Path, w0: float, w1: float, manifest_order: list[str] | None = None) -> dict[str, Any]:
    found: list[tuple[str, float, float, int]] = []
    empty: list[str] = []
    for entry in sorted(os.scandir(run_dir), key=lambda e: e.name):
        if not entry.is_dir(follow_symlinks=False):
            continue
        ft = folder_times(Path(entry.path))
        if ft is None:
            empty.append(entry.name)
        else:
            found.append((entry.name, *ft))
    found.sort(key=lambda r: (r[2], r[0]))
    boards: list[dict[str, Any]] = []
    prev_end: float | None = None
    for name, first, end, n in found:
        start = first if prev_end is None else prev_end
        boards.append({"board": name, "start": stamp(start), "first": stamp(first), "end": stamp(end),
                       "files": n, "window": overlaps(int(start), int(end), w0, w1),
                       "own_window": overlaps(int(first), int(end), w0, w1)})
        prev_end = end
    names = [b["board"] for b in boards]
    out: dict[str, Any] = {
        "rule": "end = newest file under the board folder; start = end of the board before; window = [start, end] "
                "overlaps the window, ends inclusive; file times only, no file opened",
        "run_dir": str(run_dir), "window": [stamp(w0), stamp(w1)],
        "folders": len(boards), "folders_without_files": empty,
        "closed": any(datetime.strptime(b["start"], FMT).timestamp() > w1 for b in boards),
        "window_boards": [b["board"] for b in boards if b["window"]],
        "differs_from_own_window": [b["board"] for b in boards if b["window"] != b["own_window"]],
        "boards": boards,
    }
    if manifest_order is not None:
        seen = [m for m in manifest_order if m in set(names)]
        out["suite_boards"] = len(manifest_order)
        out["order_ok"] = seen == names
        out["not_started"] = [m for m in manifest_order if m not in set(names)]
        out["not_in_suite"] = [n for n in names if n not in set(manifest_order)]
    return out


def same_window(old: dict[str, Any], new: dict[str, Any]) -> list[str]:
    """Differences that matter between a stored list and a recomputed one: the window boards and their times."""
    diffs: list[str] = []
    if old["window"] != new["window"]:
        diffs.append("window differs")
    if old["window_boards"] != new["window_boards"]:
        diffs.append("window boards differ: stored %s, now %s" % (old["window_boards"], new["window_boards"]))
    now = {b["board"]: b for b in new["boards"]}
    for b in old["boards"]:
        if not b["window"]:
            continue
        n = now.get(b["board"])
        if n is None or (n["start"], n["end"]) != (b["start"], b["end"]):
            diffs.append("times of %s differ" % b["board"])
    return diffs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--suite", help="suite manifest (board order and count)")
    ap.add_argument("--window", nargs=2, required=True, metavar=("START", "END"), help="local time, " + FMT)
    ap.add_argument("--out", required=True)
    ap.add_argument("--note", default="")
    ap.add_argument("--check", action="store_true", help="compare with --out instead of writing it")
    a = ap.parse_args(argv)
    w0, w1 = (datetime.strptime(s, FMT).timestamp() for s in a.window)
    order = None
    if a.suite:
        order = [b["id"] for b in json.loads(Path(a.suite).read_text())["boards"]]
    res = window_list(Path(a.run_dir), w0, w1, order)
    out = Path(a.out)
    brief = {k: res[k] for k in ("folders", "closed", "window_boards", "differs_from_own_window")}
    brief["n_window"] = len(res["window_boards"])
    for k in ("suite_boards", "order_ok"):
        if k in res:
            brief[k] = res[k]
    if a.check:
        diffs = same_window(json.loads(out.read_text()), res)
        print(json.dumps({"check": "same" if not diffs else "DIFFERENT", "diffs": diffs, **brief}))
        return 1 if diffs else 0
    if out.exists():
        print(json.dumps({"error": "%s exists: the list is fixed, use --check" % out}))
        return 2
    res["made_at"] = datetime.now().strftime(FMT)
    res["note"] = a.note
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({"out": str(out), **brief}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
