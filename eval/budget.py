"""Release e13 (the time plan of 2026-10-25, program.md Goal contract "Time per board"): each board's time budget grows
with the board. Nothing else in e13 differs from e12.

RULES
  route     the routing budget of a board = RATE (3) seconds per required connection, at least FLOOR_S (600) and at
            most CEIL_S (7200), computed once from the board's required connections (the rs2 manifest's
            boards[].required.required_all, frozen here per suite; the hidden test: metrics.required_connections of the
            board, computed inside the run).
  place     the budget of placing and routing = PLACE_FACTOR (2) x route: a placer gets `route` seconds, the inner
            router `route` seconds (the pinned router's own budget_s, e2e.INNER_ROUTER, no longer 300).
  scorer    the scorer's wall-clock limit of a router is the board's budget (run_suite.run_command, as before; no margin
            was ever added). The budget reaches the router as {budget_s}.
  e14       (staged, inert until eval/VERSION says e14): RATE 6 s per connection, CEIL 14400 s (4 h), records in
            <suite>-e14.json; the floor, the placing factor and everything else as in e13.
  live      the rule applies only when metrics.EVALUATOR is e13 or later (live()). Under e12 every number is the old one.
  records   eval/budget_records/<suite>.json: {"suite", "manifest_sha256", "rule", "boards": {id: {"required",
            "route_s", "place_route_s"}}}; `freeze` writes them, `check` recomputes them from the manifest.

    uv run python -m eval.budget freeze <dev-v2-rs2|place-v2-rs2>
    uv run python -m eval.budget check
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REC_DIR = ROOT / "eval" / "budget_records"
SUITE_FILES = {"dev-v2-rs2": ROOT / "eval/suites/rs/dev-v2-rs2/dev-v2-rs2.json",
               "place-v2-rs2": ROOT / "eval/suites/rs/place-v2-rs2/place-v2-rs2.json"}
RATE, FLOOR_S, CEIL_S, PLACE_FACTOR = 3.0, 600.0, 7200.0, 2.0
RATE14, CEIL14_S = 6.0, 14400.0  # e14 (program.md 2026-10-25, third bullet): 6 s per connection, at most 4 hours
RULE = "route = clamp(3 s x required connections, 600, 7200); placing and routing = 2 x route (placer route, router route)"
RULE14 = "route = clamp(6 s x required connections, 600, 14400); placing and routing = 2 x route (placer route, router route)"


def number() -> int:
    from eval import metrics

    n = metrics.EVALUATOR
    return int(n[1:]) if n[:1] == "e" and n[1:].isdigit() else 0


def v14() -> bool:
    return number() >= 14


def live() -> bool:
    from eval import metrics

    return number() >= 13


def route_s(required: int) -> float:
    rate, ceil = (RATE14, CEIL14_S) if v14() else (RATE, CEIL_S)
    return float(min(ceil, max(FLOOR_S, rate * int(required))))


def place_route_s(required: int) -> float:
    return PLACE_FACTOR * route_s(required)


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def compute(suite: str) -> dict:
    man = json.loads(SUITE_FILES[suite].read_text())
    boards = {}
    for b in man["boards"]:
        n = int(b["required"]["required_all"])
        boards[b["id"]] = {"required": n, "route_s": route_s(n), "place_route_s": place_route_s(n)}
    return {"suite": suite, "manifest_sha256": _sha(SUITE_FILES[suite]),
            "rule": RULE14 if v14() else RULE, "boards": boards}


def rec_path(suite: str) -> Path:
    """e13 keeps its records; e14's rule has its own (<suite>-e14.json), so each release recomputes its own."""
    return REC_DIR / (f"{suite}-e14.json" if v14() else f"{suite}.json")


def freeze(suite: str) -> Path:
    REC_DIR.mkdir(exist_ok=True)
    out = rec_path(suite)
    out.write_text(json.dumps(compute(suite), indent=1) + "\n")
    return out


def load(suite: str) -> dict:
    """The frozen record of a suite; refuses one that is not what the rule gives from the manifest."""
    rec = json.loads(rec_path(suite).read_text())
    if rec != compute(suite):
        raise RuntimeError(f"{suite}: budget record differs from the rule applied to the manifest")
    return rec


def for_board(suite: str, board_id: str) -> dict | None:
    """{"required", "route_s", "place_route_s"} of a board when the release is live and the suite has a record, else
    None (the old fixed budget applies)."""
    if not live() or suite not in SUITE_FILES:
        return None
    return load(suite)["boards"][board_id]


def for_input(input_board) -> dict:
    """The hidden test's way: computed from the board itself (metrics.required_connections)."""
    from eval import metrics

    n = int(metrics.required_connections(input_board)["required"])
    return {"required": n, "route_s": route_s(n), "place_route_s": place_route_s(n)}


if __name__ == "__main__":
    if sys.argv[1:2] == ["freeze"]:
        print(freeze(sys.argv[2]))
    elif sys.argv[1:2] == ["check"]:
        for s in SUITE_FILES:
            load(s)
        print("ok")
    else:
        raise SystemExit(__doc__)
