import json, zlib, struct
import numpy as np
d = json.load(open('runs/builder/e322/s2_dump.json'))['1|B.Cu']
col = dict(pin_escape=(220, 30, 30), pad_gap=(240, 150, 0), open_field=(30, 60, 220))
xs = [c[0] for c in d['cells']]; ys = [c[1] for c in d['cells']]
x0, x1, y0, y1 = min(xs) - 2, max(xs) + 2, min(ys) - 2, max(ys) + 2
S = 8   # px per mm
W, H = int((x1 - x0) * S) + 1, int((y1 - y0) * S) + 1
img = np.full((H, W, 3), 255, np.uint8)
for x, y, z in d['cells']:
    img[int((y - y0) * S), int((x - x0) * S)] = col[z]
raw = b''.join(b'\x00' + img[i].tobytes() for i in range(H))
def ch(t, b): return struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b) & 0xffffffff)
open('runs/builder/e322/s2_shared.png', 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b''))
print(W, H)
