"""Sinov (4_yigish.py dan keyin): terili nuqtalar yerga kirmaydimi, tayanch tuyog' sirpanmaydimi, to'r cho'zilib ketmaydimi"""
import numpy as np, harakat as hk
T = np.load('/tmp/eshak_ish/tor2.npz'); w = np.load('/tmp/eshak_ish/w.npz')['w']; v = T['v'].astype(float); F = T['f']; DEF = [n for n in hk.B if hk.B[n][3]]
E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1), axis=0); L0 = np.linalg.norm(v[E[:, 0]] - v[E[:, 1]], axis=1); soles = {n: np.nonzero((w[:, DEF.index(n)] > .9) & (v[:, 2] < .012))[0] for n in ('oldtuyoq_L', 'orqatuyoq_L')}
MIR = {n: (n[:-1] + ('R' if n[-1] == 'L' else 'L') if n[-2:] in ('_L', '_R') else n) for n in DEF}
for nm, (N, fn, loop, sp) in hk.CLIPS.items():
    lo = 9; st = 0; worst = None
    for i in range(N * 2 + 1):
        P = fn(min(i / N / 2, 1 - 1e-9))
        for side in (0, 1):                                     # chap yarmi va ko'zgudagi o'ng yarmi
            q = np.zeros_like(v); v_ = v * ([1, -1, 1] if side else [1, 1, 1])
            for j, n in enumerate(DEF):
                n = MIR[n] if side else n; m = w[:, j] > 0; q[m] += w[m, j][:, None] * ((v_[m] - hk.B[n][1]) @ P.R[n].T + P.pos[n])
            lo = min(lo, q[:, 2].min()); r = np.linalg.norm(q[E[:, 0]] - q[E[:, 1]], axis=1) / np.maximum(L0, .012); k = np.percentile(r, 99.9)
            if k > st: st = k; e = E[np.argsort(-r)[2]]; worst = (round(i / N / 2, 2), v[e[0]].round(2).tolist())
    print(f"{nm:8s} eng past nuqta {lo * 100:+.2f} sm | eng katta cho'zilish x{st:.2f} {worst}")
