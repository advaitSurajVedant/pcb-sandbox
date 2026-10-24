#!/bin/sh
b=pcbench__kitspace_120-channel-test-board
mkdir -p runs/e080/$b
cp data/boards/$b/input.kicad_pcb runs/e080/$b/board.kicad_pcb
cp data/boards/$b/input.kicad_pro runs/e080/$b/board.kicad_pro 2>/dev/null
uv run python -c "
from pathlib import Path
from eval import kicad_py
p=Path('runs/e080/$b')
kicad_py.run('export-dsn', p/'board.kicad_pcb', p/'board.dsn')
t=(p/'board.dsn').read_text()
i=t.find('(class'); print(t[i:i+700]); print(t[t.find('(structure'):][:600])
"
