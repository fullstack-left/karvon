"""Qo'qon arbasi: ikki katta g'ildirak, shotisi tub to'sinining davomi. Ishlatish: python -I 2_arava.py ot|eshak
Bosh nuqta = hayvonning turgan joyi (ildiz), arava orqasida. O'qlar f oldinga, s chapga, u tepaga; ot uchun metr, eshak uchun hammasi x K.
Natija: ../arava.glb (ot) yoki ../arava_kichik.glb (eshak)"""
import sys, os
D0 = os.path.dirname(os.path.abspath(__file__)); WHO = sys.argv[1]; A = os.path.dirname(os.path.dirname(D0)); sys.dont_write_bytecode = True
sys.path[:0] = [A + ('/ot/skript' if WHO == 'ot' else '/eshak/skript')]; sys.path += [A + '/eshak/skript', '/usr/local/lib/python3.13/site-packages']
import numpy as np, shakl, harakat as hk
from anjom_lib import *
OUT = os.path.dirname(D0) + '/'; K = getattr(shakl, 'K', 1.); MS = []; X3, Y3, Z3 = V3(1, 0, 0), V3(0, 1, 0), V3(0, 0, 1)
AX, RW, SW = -2.12, .95, .800                                       # g'ildirak o'qi (f), radiusi, markazining yoni
PLANK, POLE, CARVE, RIM, TREAD, SPOKE, HUB = (4, 4, 508, 296), (516, 4, 1020, 146), (512, 152, 1024, 298), (0, 302, 1024, 348), (0, 352, 1024, 392), (4, 398, 252, 436), (260, 396, 508, 438)
LEA, CLOTH, LATT, FELT, QOP, CH_F, CH_L, CARP, ROLL, ROPE, KORP = (516, 396, 1020, 438), (2, 442, 510, 638), (514, 442, 766, 638), (772, 444, 1020, 636), (4, 644, 316, 1020), (322, 642, 638, 838), (322, 842, 638, 1022), (642, 642, 1022, 858), (646, 884, 762, 1000), (772, 864, 828, 1020), (836, 864, 1020, 1020)
def pole(M, path, r, n=5, U=POLE, up=Z3, cap=True):
    """yog'och xoda: naqsh tolasi bo'yi bo'ylab (x), aylanasi y bo'yicha"""
    B = Mesh('t'); tube_m(B, path, r, n, (0, 0, 1, 1), up=up, cap=cap, ph=np.pi / n); L = np.linalg.norm(np.diff(np.asarray(path, float), axis=0), axis=1).sum(); w = min(L / 1.8, 1) * (U[2] - U[0]); x0 = U[0] + (hash((round(L, 3), len(M.v))) % 97) / 97 * (U[2] - U[0] - w)
    M.add(B.v, B.f, [[(x0 + np.clip(y, 0, 1) * w, U[1] + np.clip(x, 0, 1) * (U[3] - U[1]) * .98) for x, y in t] for t in B.uv])
def wheel(M, o, n, ns, spn, both=True):
    """to'g'in (n bo'lak), ns kegay (spn qirrali)"""
    a = np.linspace(0, 2 * PI, n + 1); hw = .036; ri = RW - .088; pt = lambda x, r, s: o + V3(r * np.cos(x), s, r * np.sin(x))
    for (r0, s0), (r1, s1), U in (((RW, -hw), (RW, hw), TREAD), ((RW, hw), (ri, hw * .8), RIM), ((ri, hw * .8), (ri, -hw * .8), RIM), ((ri, -hw * .8), (RW, -hw), RIM)):
        if not both and r0 == ri and r1 == ri: continue
        for k in range(n):
            u0 = (k * 128) % 1024; u1 = u0 + 128
            q = [pt(a[k], r0, s0), pt(a[k + 1], r0, s0), pt(a[k + 1], r1, s1), pt(a[k], r1, s1)]; T = [(u0, U[1]), (u1, U[1]), (u1, U[3]), (u0, U[3])]; M.add(q, [[0, 1, 2], [0, 2, 3]], [[T[0], T[1], T[2]], [T[0], T[2], T[3]]])
    return ri
# ================= TANA: to'sin va shoti, tub, panjara =================
M = Mesh('tana'); SH = [(-3.04, .470, 1.045, .040), (-2.10, .470, 1.040, .045), (-1.20, .465, 1.045, .045), (-.55, .440, 1.080, .040), (.10, .405, 1.125, .036), (.60, .375, 1.165, .032), (.82, .362, 1.185, .028)]
for g in (1, -1): pole(M, [V3(f, g * s, u) for f, s, u, r in SH], [q[3] for q in SH], 5)
box(M, (-2.98, -.53, 1.084), (-1.24, .53, 1.118), {'Z': PLANK, 'z': PLANK, 'x': (4, 4, 508, 40), 'X': (4, 4, 508, 40), 'y': (4, 54, 508, 90), 'Y': (4, 54, 508, 90)})
for f in (-2.93, -1.29): pole(M, [V3(f, -.63, 1.066), V3(f, .63, 1.066)], .036, 4, up=X3)
pole(M, [V3(AX, -.985, RW), V3(AX, .985, RW)], .060, 4, up=X3)
fs = np.linspace(-2.93, -1.29, 7)
for g in (1, -1):
    for f in fs: pole(M, [V3(f, g * .575, 1.06), V3(f, g * .655, 1.640)], .019, 4, up=X3, cap=False)
    for z, s, r in ((1.36, .616, .016), (1.640, .655, .025)): pole(M, [V3(-3.02, g * s, z), V3(-1.20, g * s, z)], r, 4)
box(M, (-1.275, -.545, 1.118), (-1.245, .545, 1.262), {k: CARVE if k in 'xX' else (516, 6, 1020, 30) for k in 'xXyYzZ'}, 'xXyYZ'); box(M, (-2.975, -.545, 1.118), (-2.945, .545, 1.330), {k: CARVE if k in 'xX' else (516, 6, 1020, 30) for k in 'xXyYzZ'}, 'xXyYZ')
box(M, (-1.72, -.30, 1.118), (-1.285, .30, 1.172), {k: KORP if k == 'Z' else (840, 866, 1016, 890) for k in 'xXyYzZ'}, 'xXyYZ')          # aravakash ko'rpachasi
MS.append(M); SEAT = V3(-1.50, 0, 1.172)
# ================= G'ILDIRAKLAR (o'qi tugun markazida, s bo'ylab) =================
for nm, g in (('gildirak_L', 1), ('gildirak_R', -1)):
    M = Mesh(nm); o = V3(AX, g * SW, RW); ri = wheel(M, o, 28, 16, 3)
    for k in range(16):
        x = 2 * PI * (k + .5) / 16; e = V3(np.cos(x), 0, np.sin(x)); B = Mesh('t'); tube_m(B, [o + e * .08 + Y3 * g * .03 * (-1) ** k, o + e * (ri + .012)], [.027, .019], 3, (SPOKE[1], SPOKE[0], SPOKE[3], SPOKE[2]), up=Y3, cap=False); M.add(B.v, B.f, [[(y, x_) for x_, y in t] for t in B.uv])
    pr = [(.001, .165), (.066, .160), (.092, .062), (.112, .0), (.092, -.062), (.066, -.150), (.001, -.150)]; B = Mesh('t'); lathe(B, pr, 8, HUB, V3(0, 0, 0)); M.add([o + V3(q[0], g * q[2], q[1]) for q in B.v], B.f, B.uv); MS.append(M)
# ================= XOMUT (yelka bo'yinturug'i): hayvonning 'egar' suyagiga ulanadi =================
M = Mesh('xomut__egar'); o = V3(.580, 0, 1.300 if WHO == 'ot' else 1.285); d = V3(.776, 0, .630); d /= np.linalg.norm(d); e1 = V3(-d[2], 0, d[0]); n = 14; a = np.linspace(0, 2 * PI, n + 1); Da = np.cos(a)[:, None] * e1 + np.sin(a)[:, None] * Y3
r = trace(np.tile(o, (n + 1, 1)), Da, .50, .024, ('yer', 'yol')); r = np.maximum(r, np.convolve(np.pad(r[:-1], 1, mode='wrap'), [.25, .5, .25], 'valid')[np.r_[0:n, 0]] - .006); C = o + Da * r[:, None]
tube_m(M, C, .046, 5, (FELT[0], FELT[1], FELT[2], FELT[3]), up=d, cap=False); M.uv = [[(FELT[0] + (y - FELT[1]) / (FELT[3] - FELT[1]) * 248, FELT[1] + (x - FELT[0]) / 248 * 192) for x, y in t] for t in M.uv]
rs = lambda y: np.interp(y, a, r)
for g in (1, -1):                                                    # yog'och qisqichlar
    ya = np.radians([4, 34, 68, 104, 140]); pth = []
    for y in ya: D_ = np.cos(y) * e1 + g * np.sin(y) * Y3; pth.append(o + D_ * (rs(y) + .050) + d * .030)
    pth[0] = pth[0] + e1 * .075; pole(M, pth, [.017, .022, .026, .024, .016], 4, up=d)
    h = pth[2]; tip = V3(.66, g * .371, 1.170); tube_m(M, [h, (h + tip) / 2 + V3(0, g * .02, -.03), tip], .013, 3, (ROPE[0], ROPE[1], ROPE[0] + 30, ROPE[3]), up=Z3, cap=False); tube_m(M, [V3(.61, g * .374, 1.215), V3(.61, g * .420, 1.165), V3(.61, g * .374, 1.118), V3(.61, g * .328, 1.165), V3(.61, g * .374, 1.215)], .012, 3, (ROPE[0], ROPE[1], ROPE[0] + 30, ROPE[3]), up=X3, cap=False)
FB = .02; an = np.radians(np.linspace(18, 162, 9)); D = np.stack([0 * an, np.cos(an), np.sin(an)], 1); O = np.tile(V3(FB, 0, 1.15), (9, 1)); C = O + D * trace(O, D, .6, .022)[:, None]; strip(M, C[::-1], D[::-1], np.tile(V3(1, 0, 0), (9, 1)), .075, .018, (770, 444, 220, 636))          # bel yostig'i
sh_ = lambda f: V3(f, np.interp(f, [-.55, .10, .60], [.440, .405, .375]), np.interp(f, [-.55, .10, .60], [1.080, 1.125, 1.165]))
mid = C[2:7]; pth = [sh_(FB) + V3(0, .03, -.045), sh_(FB) + V3(0, .045, .03)] + [c + d_ * .024 for c, d_ in zip(C[1:8], D[1:8])] + [(sh_(FB) + V3(0, .045, .03)) * [1, -1, 1], (sh_(FB) + V3(0, .03, -.045)) * [1, -1, 1]]; P = np.array(pth); T_ = np.gradient(P, axis=0); Nn = np.cross(T_, X3); Nn /= np.linalg.norm(Nn, axis=1)[:, None]
Nn *= np.sign((Nn * (P - V3(FB, 0, 1.0))).sum(1))[:, None]; strip(M, P[::-1], Nn[::-1], np.tile(X3, (len(P), 1)), .024, .006, (516, 396, 330, 438))        # shotini ko'tarib turgan qayish
a_ = np.radians(np.linspace(-14, -166, 9)); D = np.stack([0 * a_, np.cos(a_), np.sin(a_)], 1); O = np.tile(V3(FB, 0, 1.12), (9, 1)); C = O + D * trace(O, D, .6, .006)[:, None]; C[0] = sh_(FB) + V3(0, .0, -.03); C[-1] = C[0] * [1, -1, 1]; strip(M, C, D, np.tile(-X3, (9, 1)), .024, .004, (516, 396, 330, 438), False)
MS.append(M)
# ================= YUKLAR =================
B0 = 1.120; M = Mesh('yuk_1'); xs = (-1, -.86, -.45, .45, .86, 1); r_ = np.random.default_rng(4).uniform
for f, s, z, L, H, W_ in ((-2.34, -.345, .150, .56, .158, .172), (-2.36, .0, .152, .56, .160, .172), (-2.33, .345, .150, .56, .158, .172), (-2.38, -.18, .435, .52, .150, .175), (-2.31, .19, .430, .52, .150, .175)): sack(M, V3(f, s, B0 + z), L, H, W_, QOP, ns=6, xs=xs, tilt=r_(-.10, .10), pin=(-.86, .86), pw=3., sag=.02)
MS.append(M)
def roll(M, p, q, r, n=8):
    p, q = np.asarray(p, float), np.asarray(q, float); B = Mesh('t'); tube_m(B, [p, q], r, n, CARP, up=Z3, cap=False); M.add(B.v, B.f, B.uv); t = (q - p) / np.linalg.norm(q - p); a = np.cross(Z3, t); a /= np.linalg.norm(a); b = np.cross(t, a)
    for e, fl in ((p, True), (q, False)):
        c = [e + r * (np.cos(x) * a + np.sin(x) * b) for x in np.linspace(0, 2 * PI, n + 1)[:-1]]; uv = [((ROLL[0] + ROLL[2]) / 2 + 57 * np.cos(x), (ROLL[1] + ROLL[3]) / 2 + 57 * np.sin(x)) for x in np.linspace(0, 2 * PI, n + 1)[:-1]]; f = [[0, i, i + 1] for i in range(1, n - 1)]; f = [t_[::-1] for t_ in f] if fl else f; M.add(c, f, [[uv[i] for i in t_] for t_ in f])
M = Mesh('yuk_2'); c0, c1 = V3(-2.90, -.45, B0), V3(-2.38, .45, B0 + .36); sd_ = (322, 642, 480, 838); box(M, c0, c1, {'x': CH_F, 'X': CH_F, 'y': sd_, 'Y': sd_}, 'xXyY')
l0, l1 = V3(-2.925, -.475, B0 + .36), V3(-2.355, .475, B0 + .43); P = [[V3(f, s, z) for s in (l0[1], l1[1])] for f, z in ((l0[0], B0 + .345), (l0[0], B0 + .41), (-2.78, B0 + .475), (-2.50, B0 + .475), (l1[0], B0 + .41), (l1[0], B0 + .345))]; M.grid(P, [[(CH_L[0] + 316 * j, CH_L[1] + 180 * i / 5) for j in range(2)] for i in range(6)])
for j in (0, 1): c = [p[j] for p in P]; f = [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 5]]; f = f if j else [t[::-1] for t in f]; M.add(c, f, [[(CH_L[0] + 20 + 20 * (x % 3), CH_L[1] + 30 + 10 * x) for x in t] for t in f])
for f, z, r, h in ((-2.225, .118, .118, .46), (-1.985, .112, .112, .48), (-2.105, .315, .108, .44)): roll(M, V3(f, -h, B0 + z), V3(f, h, B0 + z), r)
roll(M, V3(-2.88, .08, B0 + .475 + .088), V3(-2.20, .16, B0 + .475 + .088), .092, 7); MS.append(M)
M = Mesh('yuk_3'); ff = np.linspace(-3.00, -1.36, 5); an = np.linspace(0, PI, 9)                 # soyabon: uch yoy, ustida mato
def hoopP(f, k, dr=0.): return [V3(f, (.672 * k + dr) * np.cos(x), 1.52 + (.90 * k + dr) * np.sin(x) ** .86) for x in an]
kk = [1., .972, 1., .972, 1.]; Po = [hoopP(f, k, .022) for f, k in zip(ff, kk)]; Pi_ = [hoopP(f, k, .004) for f, k in zip(ff, kk)]; Uo = [[(CLOTH[0] + 508 * i / 4, CLOTH[1] + 196 * j / 8) for j in range(9)] for i in range(5)]
M.grid(Po, Uo); NO = len(M.f); M.grid(Pi_, Uo, flip=True)
for i in (0, -1): M.grid([Po[i], Pi_[i]], [[(CLOTH[0] + (4 if i == 0 else 504), CLOTH[1] + 196 * j / 8) for j in range(9)]] * 2, flip=i == 0)
for j in (0, -1): M.grid([[p[j] for p in Po], [p[j] for p in Pi_]], [[(CLOTH[0] + 508 * i / 4, CLOTH[1] + 4) for i in range(5)]] * 2, flip=j == -1)
for i in (0, 2, 4): h = hoopP(ff[i], 1., -.012); h[0] = V3(ff[i], .640, 1.40); h[-1] = V3(ff[i], -.640, 1.40); pole(M, h, .015, 3, up=X3, cap=False)
MS.append(M)
# ================= UZOQ =================
M = Mesh('arava_uzoq')
for g in (1, -1):
    o = V3(AX, g * SW, RW); wheel(M, o, 14, 0, 0, both=False)
    for k in range(6): x = PI * k / 6; e = V3(np.cos(x), 0, np.sin(x)); pole(M, [o - e * .88, o + e * .88], .026, 3, U=SPOKE, up=Y3, cap=False)
    pole(M, [V3(-3.04, g * .47, 1.045), V3(-1.2, g * .465, 1.045), V3(.82, g * .362, 1.185)], .040, 3, cap=False)
    for fl in (0, 1): s = g * (.60 + (.006 if fl else 0)); q = [V3(-3.0, s, 1.11), V3(-1.2, s, 1.11), V3(-1.2, s + g * .05, 1.66), V3(-3.0, s + g * .05, 1.66)]; T = [(LATT[0], LATT[3]), (LATT[2], LATT[3]), (LATT[2], LATT[1]), (LATT[0], LATT[1])]; t = [[0, 1, 2], [0, 2, 3]]; t = t if (fl == 1) == (g < 0) else [x[::-1] for x in t]; M.add(q, t, [[T[i] for i in x] for x in t])
box(M, (-2.98, -.58, 1.07), (-1.24, .58, 1.118), {k: PLANK if k in 'zZ' else (4, 4, 508, 40) for k in 'xXyYzZ'}); pole(M, [V3(AX, -.95, RW), V3(AX, .95, RW)], .065, 3, up=X3, cap=False); MS.append(M)
M = Mesh('yuk_uzoq'); P = []; Q = []
for k, (x, e) in enumerate(((-2.90, .82), (-2.34, 1.), (-1.80, .80))): P.append([V3(x, s * e, B0 + z * e) for s, z in ((-.50, 0), (-.50, .30), (-.24, .56), (.24, .56), (.50, .30), (.50, 0))]); Q.append([(QOP[0] + 312 * j / 5, QOP[1] + 188 * k) for j in range(6)])
M.grid(P, Q)
for e, fl in ((0, True), (-1, False)): f = [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 5]]; f = [t[::-1] for t in f] if fl else f; M.add(P[e], f, [[(QOP[0] + 40 * x, QOP[1] + 60) for x in t] for t in f])
MS.append(M)
ORG = {'gildirak_L': V3(AX, SW, RW), 'gildirak_R': V3(AX, -SW, RW), 'xomut__egar': hk.B['egar'][1]}
cnt = export(MS, lambda n: ORG.get(n, V3(0, 0, 0)), OUT + 'arava.png', OUT + ('arava.glb' if WHO == 'ot' else 'arava_kichik.glb'), K=K, empties=[('orindiq', SEAT)])
near = sum(v for k, v in cnt.items() if not k.endswith('uzoq')); print('yaqin', near, 'uzoq', cnt['arava_uzoq'], '| o\'q', round(AX * K, 3), 'm, g\'ildirak diametri', round(2 * RW * K, 3), 'orindiq', (SEAT * K).round(3), 'uchi', round(.82 * K, 3), 'orqasi', round(-3.04 * K, 3))
