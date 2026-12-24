"""SDF -> zich to'r (faqat s>=0 yarmi). Natija: /tmp/eshak_ish/zich.npz"""
import sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, shakl
from skimage.measure import marching_cubes
Q = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0      # 1 = to'liq, 2 = qo'pol
out = sys.argv[2] if len(sys.argv) > 2 else '/tmp/eshak_ish/zich.npz'
def axis(parts):
    a = [parts[0][0]]
    for x0, x1, h in parts:
        n = max(int(round((x1 - x0) / (h * Q))), 1); a += list(np.linspace(x0, x1, n + 1)[1:])
    return np.array(a, np.float32)
F = axis([(-1.0, .86, .0075), (.86, 1.42, .0034)])
Sx = np.concatenate([[-.004 * Q], axis([(0, .165, .0036), (.165, .345, .0075)])]).astype(np.float32)
U = axis([(-.016, .12, .005), (.12, 1.17, .0075), (1.17, 2.24, .0036)])
print(len(F), len(Sx), len(U), len(F) * len(Sx) * len(U) / 1e6, 'M')
S = shakl.build(); t = time.time()
D = np.empty((len(F), len(Sx), len(U)), np.float32)
for i0 in range(0, len(F), 24):
    f = F[i0:i0 + 24]; g = np.stack(np.meshgrid(f, Sx, U, indexing='ij'), -1).reshape(-1, 3).astype(np.float32)
    g[:, 1] = np.abs(g[:, 1])
    d = S(g); D[i0:i0 + 24] = d.reshape(len(f), len(Sx), len(U))
print('sdf', time.time() - t)
v, fc, _, _ = marching_cubes(D, 0.0)
def m(ax, x): return np.interp(x, np.arange(len(ax)), ax)
V = np.stack([m(F, v[:, 0]), m(Sx, v[:, 1]), m(U, v[:, 2])], 1)
print('verts', len(V), 'tris', len(fc), time.time() - t)
# s = 0 tekisligida kesib, chetini aniq nolga qo'yamiz
neg = V[:, 1] < 0
keep = ~np.all(neg[fc], axis=1); fc = fc[keep]
V[neg, 1] = 0
np.savez(out, v=V.astype(np.float32), f=fc.astype(np.int32))
