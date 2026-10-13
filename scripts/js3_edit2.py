from pathlib import Path
p = Path("tests/test_place_search.py"); s = p.read_text()
s = s.replace('[str(tmp_path / "fixed.json")][:0] + ["--budget-s"', '["--budget-s"').replace('    tail = ["--budget-s", "300", "--channel", "1"]\n', '')
s = s.replace('''    on, log = _commands(tmp_path / "b", monkeypatch, True) if (tmp_path / "b").mkdir() is None else (None, None)
''', '''    (tmp_path / "b").mkdir()
    on, log = _commands(tmp_path / "b", monkeypatch, True)
''')
p.write_text(s)
