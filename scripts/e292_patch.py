import shutil
from pathlib import Path
p = Path('router/e292_launch.py')
s = p.read_text()
s = s.replace('        for ext in (".kicad_pro", ".kicad_dru"):  # the scorer keeps', '        for ext in SIDE:  # the scorer keeps')
s = s.replace('''            if placed.with_suffix(ext).exists() and not routed.with_suffix(ext).exists():
                shutil.copy(placed.with_suffix(ext), routed.with_suffix(ext))''', '''            if (d / ("placed" + ext)).exists() and not (d / ("routed" + ext)).exists():
                shutil.copy(d / ("placed" + ext), d / ("routed" + ext))''')
s = s.replace('''    for ext in (".kicad_pro", ".kicad_dru"):  # sidecars as the placer wrote them, else the input's
        if not placed.with_suffix(ext).exists() and (d / ("input" + ext)).exists():
            shutil.copy(d / ("input" + ext), placed.with_suffix(ext))''', '''    for ext in SIDE:  # sidecars as the placer wrote them, else the input's
        if not (d / ("placed" + ext)).exists() and (d / ("input" + ext)).exists():
            shutil.copy(d / ("input" + ext), d / ("placed" + ext))''')
s = s.replace('BASE = [', 'SIDE = (".kicad_pro", ".kicad_dru", ".designer.json", ".required.json", ".layout.json")\nBASE = [', 1)
p.write_text(s)
for d in Path('runs/builder/e292/dry/LiPoSensor_lipo_sensor').iterdir():
    for e in ('.designer.json', '.required.json', '.layout.json'):
        for t in ('placed', 'routed'):
            if not (d / (t + e)).exists():
                shutil.copy(d / ('input' + e), d / (t + e))
print(s.count('SIDE'))
