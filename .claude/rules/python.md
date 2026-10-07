---
paths:
  - "**/*.py"
---
- Python >= 3.11, standard library plus packages in pyproject.toml. Run with `uv run`.
- Scripts print at most 20 lines or one JSON summary; details go to files under runs/ or your area.
- Units: millimetres. KiCad board coordinates (y grows downward). Convert to nm only at file I/O boundaries.
- Tests: tests/ (builder), eval/tests/ (referee). Run `tools/q uv run pytest -q <path>`.
- Long jobs: tools/gpu-run for GPU work; otherwise keep any single command under ~10 minutes.
