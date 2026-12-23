"""tor2.npz -> bo'yalgan ko'rinish uchun xom fayl (indeksiz)"""
import sys, numpy as np
T = np.load('/tmp/ot_ish/tor2.npz'); k = sys.argv[1] if len(sys.argv) > 1 else ''; k = '' if k == '-' else k
v, f, n, uv, ur = T[k + 'v'], T[k + 'f'], T[k + 'n'], T[k + 'uv'], T[k + 'uvr']; M = [1, -1, 1]
P = np.concatenate([v[f], (v * M)[f][:, ::-1]]).reshape(-1, 3); N = np.concatenate([n[f], (n * M)[f][:, ::-1]]).reshape(-1, 3); U = np.concatenate([uv, ur[:, ::-1]]).reshape(-1, 2).copy(); U[:, 1] = 1 - U[:, 1]
G = lambda a: np.stack([a[:, 1], a[:, 2], a[:, 0]], 1).reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3).astype('<f4')
with open('/tmp/ot_sinov/r.bin', 'wb') as o: np.array([len(P)], '<i4').tofile(o); G(P).tofile(o); G(N).tofile(o); U.reshape(-1, 3, 2)[:, ::-1].reshape(-1, 2).astype('<f4').tofile(o)
print(len(P) // 3)
