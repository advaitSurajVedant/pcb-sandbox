"""Make the board-level-graphs patch for tools/pcb (pcb-5mdl): edits runs/builder/pcb-5mdl/b/tools/pcb only."""
p = "runs/builder/pcb-5mdl/b/tools/pcb"
s = open(p).read()


def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:60])
    s = s.replace(old, new)


rep('def read(path, limit=None):\n', '''def board_levels_page():
    """The checked page of completion and clean boards by size and density (made by scripts/board_levels.py)."""
    try:
        with open_safe(ROOT / "runs/board-levels/index.html") as fh:
            data = fh.read()
        return data if isinstance(data, bytes) else data.encode()
    except (OSError, ValueError):
        return ("<!doctype html><meta charset=utf-8><title>Board levels</title><body style='font:16px system-ui;padding:2rem'>"
                "The board-level graphs are not made yet. In the repository run <code>python3 scripts/board_features.py</code>, "
                "then <code>python3 scripts/board_levels.py</code>.</body>").encode()


def read(path, limit=None):
''')
rep('''            if url.path in ("/api/live", "/api/state"):''', '''            if url.path == "/board-levels":
                return self.send(200, board_levels_page(), "text/html; charset=utf-8")
            if url.path in ("/api/live", "/api/state"):''')
rep('''<header><div><h2>Router versions</h2><div class="sub" id="vsub">Scored by the referee; only results under one evaluator release are comparable.</div></div>''',
    '''<header><div><h2>Boards completed and routed clean, by size and density</h2><div class="sub" id="vsub">For each router version: how many boards it completes and routes clean, by board size and density. Drawn from the referee's stored results; as fresh as the last run of scripts/board_levels.py.</div></div>''')
rep('''
            <div class="seg" id="metricseg"><button type="button" data-k="t2" aria-pressed="true">Completion</button><button type="button" data-k="clean" aria-pressed="false">Clean boards</button></div></div></header>''',
    '''
            </div></header>''')
rep('''<div class="legend" id="vlegend"></div><div id="vchart"></div>''',
    '''<iframe id="blframe" src="/board-levels" title="Completion and clean boards by board size and density, per router version" loading="lazy" style="width:100%;height:900px;border:0"></iframe>''')
rep('''  for (const b of $("metricseg").querySelectorAll("button")) { b.setAttribute("aria-pressed", String(b.dataset.k === metric)); b.onclick = () => { metric = b.dataset.k; renderProgress(); }; }
''', '')
rep('''  $("vsub").textContent = "Scored by the referee. Only results under one evaluator release and one suite are comparable. Click a version for its boards." + note;''',
    '''  $("vsub").textContent = "Graphs: per router version, from the referee's stored results, as fresh as the last run of scripts/board_levels.py. The table below follows the pickers; click a version for its boards." + note;''')
mark = '  // table: newest first; a row opens the boards'
a = s.index('  const ch = (P.champions || {})[suiteSel];\n  const champ = ch')
assert s.count(mark) == 1
b = s.index(mark)
s = s[:a] + s[b:]
open(p, "w").write(s)
print("ok")
