from pathlib import Path
f = Path(__file__).parent / "e261_build.py"
s = f.read_text()
s = s.replace("for mouth in (0.5, 1.0, 1.6, 2.4, 3.4):", "for mouth, Lsel in [(m_, l_) for m_ in (0.5, 1.0, 1.6, 2.4, 3.4) for l_ in range(nl)]:")
s = s.replace("                    if not st or not gl:", "                    st = {c for c in st if c[0] == Lsel}; gl = {c for c in gl if c[0] == Lsel}\n                    if not st or not gl:")
f.write_text(s)
