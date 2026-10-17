title: Let `uv run pytest` find the repository's own packages (one line in pyproject.toml)
author: supervisor
status: accepted

In short: this is about a small setup gap that costs the builder a step's turn now and then. The documented way to
run a test file (`tools/q uv run pytest tests/<file>`) fails before any test runs, with "No module named 'router'",
because plain pytest does not put the repository folder on Python's import path; `uv run python -m pytest` does, so
the agents retry that way. It came up now because it happened again this cycle. Question: may one line be added to
the test settings so both ways work? Options: (A) add it: every test run works on the first try, and nothing else
changes (tests that already pass still pass, the same ones are collected); cost: none known. (B) leave it: agents
keep losing a turn when they use the documented command. I would pick A. If you don't answer, nothing breaks; the
agents keep retrying with `python -m pytest`. No other decision depends on this.

problem: 20 of the 1135 tools/q logs in runs/logs/ fail collection with `ModuleNotFoundError: No module named 'router'`
  (`rg -l "No module named 'router'" runs/logs/`), the newest runs/logs/20261016-203509-uv-4.log (builder, cycle
  20261016-202749-c1, tests/test_open_moves.py and tests/test_place_search.py). Two seconds later the same files pass
  with `uv run python -m pytest` (runs/logs/20261016-203511-uv-4.log, 28 passed). pyproject.toml's
  [tool.pytest.ini_options] sets testpaths but no pythonpath, and there is no root conftest.py. Bead specs and
  CLAUDE.md name `tools/q uv run pytest ...`, so the failing form is the documented one.
proposal: in pyproject.toml, under [tool.pytest.ini_options], add the line
      pythonpath = ["."]
  (pytest >= 7 option; it prepends the rootdir to sys.path for every run.)
expected effect: tiers none (no code or evaluator change); tokens: saves about one builder turn whenever the
  documented command is used on a test file that imports router/ (20 times so far); risk: very low; `python -m pytest`
  already puts the repository folder first on the import path, so imports resolve the same way.
verify: `tools/q uv run pytest -q tests/test_open_moves.py` passes, and the full `tools/q uv run python -m pytest -q`
  gives the same pass count as before the change.
rollback: delete the line.
decision: accepted by the human on 2026-10-17
