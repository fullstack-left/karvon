"""npz to'r -> xom fayl (Godot ko'ruvchisi uchun): python3 xom.py kirish.npz chiqish.bin [v f kalitlari]"""
import sys, numpy as np
d = np.load(sys.argv[1]); kv, kf = (sys.argv[3], sys.argv[4]) if len(sys.argv) > 4 else ('v', 'f')
v, f = d[kv].astype(np.float64), d[kf]
n = len(v); V = np.concatenate([v, v * [1, -1, 1]]); F = np.concatenate([f, f[:, ::-1] + n])
fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V); [np.add.at(N, F[:, i], fn) for i in range(3)]
mid = np.abs(v[:, 1]) < 1e-6; q = N[:n].copy(); q[mid, 1] = 0; N[:n] = q; q = N[n:].copy(); q[mid, 1] = 0; N[n:] = q
N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
vol = (V[F[:, 0]] * np.cross(V[F[:, 1]], V[F[:, 2]])).sum(); 
if vol < 0: F = F[:, ::-1]; N = -N
G = lambda a: np.stack([a[:, 1], a[:, 2], a[:, 0]], 1).astype('<f4')        # Godot: x=s, y=u, z=f
with open(sys.argv[2], 'wb') as o:
    np.array([len(V), F.size], '<i4').tofile(o); G(V).tofile(o); G(N).tofile(o); F[:, ::-1].astype('<i4').tofile(o)
print('nuqta', len(V), 'uchburchak', len(F))
