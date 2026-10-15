.venv/bin/python -c "import shapely;print('venv shapely ok')"
.venv/bin/python -c "import pcbnew;print('venv pcbnew ok')"
PYTHONPATH=/usr/lib/python3/dist-packages .venv/bin/python -c "import shapely,pcbnew;print('combo ok')"
