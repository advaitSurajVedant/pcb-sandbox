import sys
from pathlib import Path
sys.path.insert(0, '.')
from router.learn.viaspot import scope, stage as S  # noqa: E402
dsn, routed, inp = sys.argv[1:4]
nets = {o["net"] for o in S.via_opens(routed, inp)}
t = Path(dsn).read_text()
names = {scope._unq(m.group(2)) for m in scope._NET.finditer(t)}
print(sorted(nets - names)[:5])
