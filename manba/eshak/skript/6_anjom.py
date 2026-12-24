"""Eshak anjomi: to'qim, arqonli yugan, jilov, ikki xil yuk. Nomi "nima__ushlagich", ulash otnikidek (transform = birlik).
Hisob ot kattaligida, eksportda x shakl.K. Natija: ../eshak_anjom.glb"""
import sys, os
D0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D0); sys.path.append('/usr/local/lib/python3.13/site-packages')
import numpy as np, harakat as hk
from anjom_lib import *
OUT = os.path.dirname(D0) + '/'; ROPE, BAND = (4, 626, 124, 1020), (516, 622, 900, 688); MS = []; FC = -.03; rr = .0125
def drape(f0, f1, bot, nf, na, off, U, rim, k_=1.17):
    """matoni eshak ustiga tashlaydi: tepadan yopishadi, eng keng joydan pastda tik osiladi"""
    P = np.zeros((nf, na, 3)); half = na // 2
    for i, x in enumerate(np.linspace(0, 1, nf)):
        f = f0 + (f1 - f0) * x; an = np.radians(np.linspace(90, -48, 70)); O = np.tile(V3(f, 0, k_), (70, 1)); D = np.stack([0 * an, np.cos(an), np.sin(an)], 1); r = trace(O, D, .60, off)
        L = O + D * r[:, None]; L[0, 1] = 0; s_ = np.maximum.accumulate(L[:, 1]); s_ = np.convolve(np.pad(s_, 4, mode='edge'), np.ones(9) / 9, 'valid'); s_[0] = 0; L[:, 1] = np.maximum(s_, L[:, 1]); cor = bot + .03 * abs(2 * x - 1) ** 5
        k = np.nonzero(L[:, 2] < cor)[0]; k = k[0] if len(k) else 69; L = L[:k + 1]; q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); t = np.linspace(0, q[-1], half + 1)
        row = np.stack([np.interp(t, q, L[:, j]) for j in range(3)], 1); P[i, half:] = row; P[i, :half + 1] = (row * [1, -1, 1])[::-1]
    M.grid(P, [[(U[0] + (U[2] - U[0]) * j / (na - 1), U[1] + (U[3] - U[1]) * (1 - i / (nf - 1))) for j in range(na)] for i in range(nf)])
    ring = [(i, 0) for i in range(nf)] + [(nf - 1, j) for j in range(1, na)] + [(i, na - 1) for i in range(nf - 2, -1, -1)] + [(0, j) for j in range(na - 2, -1, -1)]
    def inn(i, j): q = P[i, j].copy(); c = V3(q[0] * .94 + (f0 + f1) / 2 * .06, 0, k_); d_ = c - q; return q + d_ / np.linalg.norm(d_) * rim
    M.grid([[P[i, j] for i, j in ring], [inn(i, j) for i, j in ring]], [[(U[0] + 3 + 2 * (k % 2), y) for k in range(len(ring))] for y in (U[3] + 4, U[3] + 12)]); return P
def rope(path, r=rr, n=3, U=ROPE, up=V3(0, 0, 1)): L = np.linalg.norm(np.diff(np.asarray(path), axis=0), axis=1).sum(); tube_m(M, path, r, n, (U[0], U[1], U[0] + 40, U[1] + min(L * 620, 390)), up=up, cap=False)
# ================= TO'QIM: qalin namat, ayil, quyushqon arqoni =================
M = Mesh('toqim__egar'); TQ = drape(-.36, .27, 1.09, 4, 9, .045, (4, 294, 1020, 6), .052)
a = np.radians(np.linspace(-20, -160, 9)); D = np.stack([0 * a, np.cos(a), np.sin(a)], 1); O = np.tile(V3(.06, 0, 1.12), (9, 1)); C = O + D * trace(O, D, .6, .005)[:, None]; C[0] = V3(.06, abs(TQ[2, -1, 1]) - .01, 1.10); C[-1] = C[0] * [1, -1, 1]; strip(M, C, D, np.tile(V3(-1, 0, 0), (9, 1)), .030, .004, BAND, False)
q = [V3(-.35, .150, 1.485), V3(-.50, .150, 1.440), V3(-.64, .110, 1.360), V3(-.735, .045, 1.290), V3(-.752, 0, 1.280)]; pts = []
for p in q: c0 = V3(max(p[0], -.60), 0, 1.20); d_ = p - c0; d_ /= np.linalg.norm(d_); pts.append(c0 + d_ * trace(c0[None], d_[None], .5, .012, ('yer', 'dum'))[0])
pts[-1][1] = 0; rope(pts + [p * [1, -1, 1] for p in pts[-2::-1]], .011); MS.append(M)
# ================= YUGAN: arqon =================
M = Mesh('yugan__yugan'); hs = ('yer', 'quloq', 'yol', 'qovoq'); hd = lambda x, v, s=0.: shakl.H(x, v, s); ax = hd(.1, 0) - hd(0, 0); ax /= np.linalg.norm(ax); up = hd(0, .1) - hd(0, 0); up /= np.linalg.norm(up)
def ringh(cx, cv, tilt, a0, a1, n, r_, closed=False):
    o = hd(cx, cv); u1 = up * np.cos(tilt) + ax * np.sin(tilt); a = np.radians(np.linspace(a0, a1, n)); D = np.cos(a)[:, None] * u1 + np.sin(a)[:, None] * V3(0, 1, 0); r = trace(np.tile(o, (n, 1)), D, .30, r_ * .45, hs); q = np.concatenate([[r[-2] if closed else r[0]], r, [r[1] if closed else r[-1]]]); r = np.maximum(r, np.convolve(q, [.25, .5, .25], 'valid')); C = o + D * r[:, None]; rope(C, r_, up=ax); return C
ringh(.335, -.004, 0., 0, 360, 10, .0115, True); CH = ringh(-.030, -.030, -.12, -84, 84, 9, .0115)         # quloq orqasidan
for g in (1, -1):
    h0 = shakl.head_local(CH[-1 if g > 0 else 0][None])[0]; xs = [h0[0], .13, .24, .335, .455]; vs = [h0[2], -.040, -.056, -.050, -.044]; O = np.array([hd(x, v) for x, v in zip(xs, vs)]); C = O + V3(0, g, 0) * trace(O, V3(0, g, 0), .25, .005, hs)[:, None]; rope(C, .0115, up=V3(0, 1, 0)); BS = abs(C[-1, 1])
MS.append(M)
# ================= JILOV =================
M = Mesh('jilov__jilov'); T0 = hk.TIZGIN; B0 = hk.SUVLUQ * [1, 0, 1]
for g in (1, -1): rope([T0 + (B0 - T0) * k + V3(0, g * s, z) for k, s, z in ((1., BS, 0), (.78, .110, -.050), (.52, .125, -.075), (.26, .085, -.040), (0, .012, 0))], .0105)
MS.append(M)
# ================= YUK 1: ikki qop =================
M = Mesh('yuk_1__egar'); c0, L, H, W = V3(-.23, .478, 1.235), .345, .235, .140
for g in (1, -1): sack(M, c0 * [1, g, 1], L, H, W, (4, 306, 508, 614), g=g, tilt=np.radians(9), pin=(-.42, .42))
for x in (-.42, .42):                                                                        # orqadan o'tgan arqon: qopni tashqaridan o'rab, to'qim ustidan
    f = c0[0] + x * L; top = 1.17 + float(trace(V3(f, 0, 1.17)[None], V3(0, 0, 1), .6, .058)[0]); half = [V3(f, 0, top), V3(f, .16, top - .025), V3(f, .315, top - .055), V3(f, .47, 1.470), V3(f, .590, 1.360), V3(f, .628, 1.200), V3(f, .555, 1.010), V3(f, .40, 1.000)]
    rope([p * [1, -1, 1] for p in half[:0:-1]] + half, .0125, up=V3(1, 0, 0))
MS.append(M)
# ================= YUK 2: xurjun, to'rva, qovoq idish =================
M = Mesh('yuk_2__egar'); KI = (516, 306, 1020, 616); hf = .215; fx = -.12; P = []; Q = []; na = 7
for i, f in enumerate((fx - hf, fx + hf)):                                                     # yelkadan o'tgan gilam
    an = np.radians(np.linspace(10, 170, na)); O = np.tile(V3(f, 0, 1.17), (na, 1)); D = np.stack([0 * an, np.cos(an), np.sin(an)], 1); P.append(O + D * trace(O, D, .7, .062)[:, None]); Q.append([(KI[0] + 500 * i, 340 + 236 * j / (na - 1)) for j in range(na)])
M.grid(P, Q)
for g in (1, -1):                                                                            # ikki cho'ntak
    rows = [(1.300, .030, .94), (1.285, .075, .98), (1.13, .118, 1.04), (.965, .100, 1.05), (.925, .030, .98)]; P = []; Q = []
    for k, (z, t, wd) in enumerate(rows):
        s0 = .385 - .03 * (z - 1.1); P.append([V3(fx + x * hf * wd, g * (s0 + y * t), z) for x, y in ((-1, -.6), (-1, .5), (-.55, 1), (.55, 1), (1, .5), (1, -.6), (-1, -.6))]); Q.append([(KI[0] + 500 * j / 6, KI[1] + 4 + 290 * k / 4) for j in range(7)])
    M.grid(P, Q)
    for e in (0, -1): M.add(P[e][:6], [[0, 1, 2], [0, 2, 3], [0, 3, 5], [3, 4, 5]], [[(KI[0] + 6 + 3 * x, KI[1] + 8) for x in t] for t in ([0, 1, 2], [0, 2, 3], [0, 3, 5], [3, 4, 5])])
    for x in (-.9, .9): lathe(M, [(.001, 0), (.018, -.035), (.024, -.095), (.001, -.100)], 4, (516, 694, 636, 1020), V3(fx + x * hf, g * .425, .950))
lathe(M, [(.001, .10), (.045, .085), (.115, -.01), (.105, -.12), (.001, -.17)], 6, (132, 624, 508, 1020), V3(-.455, .400, 1.150)); rope([V3(-.455, .400, 1.245), V3(-.440, .335, 1.400), V3(-.36, .20, 1.510)], .010, up=V3(1, 0, 0))
lathe(M, [(.014, .175), (.022, .11), (.052, .065), (.032, .02), (.080, -.055), (.060, -.115), (.001, -.130)], 6, (644, 694, 1020, 1020), V3(-.455, -.390, 1.170)); rope([V3(-.455, -.385, 1.290), V3(-.440, -.330, 1.400), V3(-.36, -.20, 1.510)], .010, up=V3(1, 0, 0))
MS.append(M)
export(MS, lambda n: hk.B[n.split('__')[1]][1], OUT + 'eshak_anjom.png', OUT + 'eshak_anjom.glb', K=shakl.K, names_axis=('jilov__jilov',), B=hk.B['jilov'])
