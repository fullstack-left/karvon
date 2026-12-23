"""uchish davrida tuyog' balandligi va burchaklar jadvali"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np, harakat as hk
heel = lambda P, n: P.pos[n] + P.R[n] @ (np.array([hk.B[n][2][0] - .125, hk.B[n][2][1], 0]) - hk.B[n][1])
for nm in sys.argv[1:]:
    G = hk.CLIPS[nm][1]
    for limb in ('LF', 'LH'):
        old, g, du, off = G.params(limb); n = ('oldtuyoq_' if old else 'orqatuyoq_') + 'L'; print(nm, limb); rows = []
        for x in np.linspace(0, 1, 13):
            p = min(du + (1 - du) * x, 1 - 1e-6); P = G((off + p) % 1); t = P.tip(n); h = heel(P, n); a = lambda q: np.degrees(np.arctan2(P.R[q][2, 0], P.R[q][0, 0]))
            q = [m + 'L' for m in (hk.OLD if old else hk.ORQA)]; an = [round(float(a(m))) for m in q]
            rows.append([round(x, 2), t[0].round(3), t[2].round(3), h[2].round(3)] + an)
        for r in rows: print('  x%.2f uch f %+.3f u %+.3f tovon %+.3f ' % tuple(r[:4]), r[4:])
