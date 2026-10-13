from pathlib import Path
p = Path("tests/test_place_search.py"); s = p.read_text()
s = s.replace("Path(cmd[4])", "Path(cmd[5])").replace("assert cmd[5:] == ", "assert cmd[6:] == ").replace("b[:-1][5:] == a[5:]", "b[:-1][6:] == a[6:]")
p.write_text(s)
