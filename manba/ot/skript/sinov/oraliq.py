"""kalit kadrlar orasida (chiziqli/slerp) tayanch tuyog' uchi qancha og'adi: Godot'dagi oraliq kadrlar hisobi (python)"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np, harakat as hk
from scipy.spatial.transform import Rotation as Ro, Slerp
def local(P):
    o = {}
    for n in hk.ORDER:
        p = hk.B[n][0]; o[n] = (P.R[p].T @ P.R[n] if p else P.R[n], P.t.get(n, np.zeros(3)) if not p else P.R[p].T @ np.asarray(P.t.get(n, np.zeros(3)), float))
    return o
def mix(a, b, x):
    P = hk.Pose(); P.t = {}
    for n in hk.ORDER:
        p = hk.B[n][0]; r = Slerp([0, 1], Ro.from_matrix([a[n][0], b[n][0]]))(x).as_matrix(); t = a[n][1] * (1 - x) + b[n][1] * x; P.R[n] = P.R[p] @ r if p else r; P.t[n] = P.R[p] @ t if p else t
    P.fk(); return P
if __name__ == '__main__':
    for nm in sys.argv[1:]:
        N, G, _, v = hk.CLIPS[nm]; L = [local(G(i / N)) for i in range(N)]
        for l in hk.LIMBS:
            old, g, du, off = G.params(l); n = ('oldtuyoq_' if old else 'orqatuyoq_') + l[0]; a = int(round(off * N)); k = int(round(du * N)); o = []
            for i in range(a, a + k):
                for x in (0, .5): t = mix(L[i % N], L[(i + 1) % N], x).tip(n); want = (G.xF if old else G.xH) + G.v * G.T * du * (.5 - (i + x - a) / N / du); o.append((round((t[0] - want) * 1000, 1), round(t[2] * 1000, 1)))
            print(nm, l, [tuple(map(float, q)) for q in o])
