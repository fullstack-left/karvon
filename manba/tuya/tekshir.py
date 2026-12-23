"""Sinov: terili nuqtalar yerga kirmaydimi, tayanch oyoq sirpanmaydimi, to'r cho'zilib ketmaydimi (4_yigish.py dan keyin)"""
import numpy as np, harakat as hk
T = np.load('/tmp/tuya_ish/tor2.npz'); w = np.load('/tmp/tuya_ish/w.npz')['w']; v = T['v'].astype(float); F = T['f']; DEF = [n for n in hk.B if hk.B[n][3]]
E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1), axis=0); L0 = np.linalg.norm(v[E[:, 0]] - v[E[:, 1]], axis=1); soles = {n: np.nonzero((w[:, DEF.index(n)] > .9) & (v[:, 2] < .012))[0] for n in ('oldtovon_L', 'orqatovon_L')}
for nm, (N, fn, loop, sp) in hk.CLIPS.items():
    lo = 9; slip = 0; st = 0; prev = None; low_leg = 9; hist = {n: [] for n in soles}
    for i in range(N + 1):
        P = fn(i / N); P.fk(); q = np.zeros_like(v)
        for j, n in enumerate(DEF):
            m = w[:, j] > 0; q[m] += w[m, j][:, None] * ((v[m] - hk.B[n][1]) @ P.R[n].T + P.pos[n])
        lo = min(lo, q[:, 2].min()); r = np.linalg.norm(q[E[:, 0]] - q[E[:, 1]], axis=1) / np.maximum(L0, .012); st = max(st, np.percentile(r, 99.9))
        for n, ix in soles.items(): hist[n].append(q[ix, 2].min())
        if prev is not None and (sp or nm == 'turish'):
            for n, ix in soles.items():
                on = np.ones(len(ix), bool)
                if q[ix, 2].max() < .016 and prev[ix, 2].max() < .016: slip = max(slip, np.abs((q[ix, 0] - prev[ix, 0])[on] * hk.FPS + sp).max())
        prev = q
    print(f"{nm:8s} eng past nuqta {lo * 100:+.1f} sm | tayanch sirpanishi {slip * 100:.1f} sm/s | eng katta cho'zilish x{st:.2f} | tovon balandligi oldi {min(hist['oldtovon_L']) * 100:.1f}..{max(hist['oldtovon_L']) * 100:.1f}, orqa {min(hist['orqatovon_L']) * 100:.1f}..{max(hist['orqatovon_L']) * 100:.1f} sm")
