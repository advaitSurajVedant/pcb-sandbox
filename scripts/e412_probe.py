import sys
sys.path.insert(0, 'scripts'); sys.path.insert(0, 'tools')
import section_route3 as R3
name, rd, d, bundles, clear, wins = R3.prep("Nunchuk")
for k, v in d.items():
    print(k, len(v) if hasattr(v, '__len__') else v)
print(d.get('vias', [])[:2])
print(wins)
