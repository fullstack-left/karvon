"""Ot anjomi: har to'r nomi "nima__ushlagich". GLB ichida to'r markazi ushlagich nuqtasida turadi,
o'yinda BoneAttachment3D(ushlagich) ichiga transform = birlik qilib qo'yiladi. Natija: ../anjom.glb"""
import bpy, bmesh, sys, os
D0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D0); sys.path.append('/usr/local/lib/python3.13/site-packages')
import numpy as np, shakl, harakat as hk
from mathutils import Vector
OUT = os.path.dirname(D0) + '/'; S = shakl.build(); V3 = lambda *a: np.array(a, float); PI = np.pi
def sdf(p, skip=('yer',)): p = np.atleast_2d(p).astype(np.float32).copy(); p[:, 1] = np.abs(p[:, 1]); return S(p, skip=skip)
def trace(O, D, r0=.8, off=.0, skip=('yer',)):
    """tashqaridan ichkariga: O + r D nuqta teridan 'off' masofada bo'ladigan eng katta r"""
    O = np.atleast_2d(O).astype(float); D = np.broadcast_to(np.atleast_2d(D), O.shape); out = np.zeros(len(O)); done = np.zeros(len(O), bool)
    for r in np.linspace(r0, 0, 260):
        h = sdf(O + D * r, skip) < off + .0015; out[h & ~done] = r; done |= h
        if done.all(): break
    return out
class Mesh:
    def __init__(s, name): s.name = name; s.v = []; s.f = []; s.uv = []
    def add(s, v, f, uv): b = len(s.v); s.v += [np.asarray(q, float) for q in v]; s.f += [[i + b for i in t] for t in f]; s.uv += [[tuple(q) for q in t] for t in uv]
    def grid(s, P, U, flip=False):
        n, m = len(P), len(P[0]); f = []; uv = []
        for i in range(n - 1):
            for j in range(m - 1):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; q = q[::-1] if flip else q
                for t in ([q[0], q[1], q[2]], [q[0], q[2], q[3]]):
                    pts = [P[x][y] for x, y in t]
                    if min(np.linalg.norm(np.subtract(pts[k], pts[(k + 1) % 3])) for k in range(3)) < 1e-6: continue
                    f.append([x * m + y for x, y in t]); uv.append([U[x][y] for x, y in t])
        s.add([P[i][j] for i in range(n) for j in range(m)], f, uv)
def tube_m(M, path, rad, n, U, up=V3(0, 1, 0), cap=True, sq=1., ph=0.):
    path = np.asarray(path, float); rad = np.broadcast_to(rad, len(path)); T = np.gradient(path, axis=0); P = []; Q = []
    for k, (p, t, r) in enumerate(zip(path, T, rad)):
        t = t / np.linalg.norm(t); a = np.cross(up, t); a /= np.linalg.norm(a); b = np.cross(t, a)
        P.append([p + r * (np.cos(x + ph) * a + sq * np.sin(x + ph) * b) for x in np.linspace(0, 2 * PI, n + 1)]); Q.append([(U[0] + (U[2] - U[0]) * j / n, U[1] + (U[3] - U[1]) * k / (len(path) - 1)) for j in range(n + 1)])
    M.grid(P, Q)
    if cap:
        for e, fl in ((0, True), (-1, False)):
            f = [[0, i, i + 1] for i in range(1, n - 1)]; f = [t[::-1] for t in f] if fl else f; M.add(P[e][:-1], f, [[(U[0] + 4 + 6 * (x % 3), U[1] + 4 + 6 * (x // 3)) for x in t] for t in f])
def lathe(M, prof, n, U, c):
    P = []; Q = []; L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.asarray(prof, float), axis=0).T))]); L /= L[-1]
    for (r, z), l in zip(prof, L): P.append([c + V3(r * np.cos(x), r * np.sin(x), z) for x in np.linspace(0, 2 * PI, n + 1)]); Q.append([(U[0] + (U[2] - U[0]) * j / n, U[1] + (U[3] - U[1]) * l) for j in range(n + 1)])
    M.grid(P, Q)
def strip(M, C, Nn, Wd, hw, th, U, three=True):
    """tasma: C markaz chizig'i, Nn tashqariga, Wd eniga. three: qirralari teriga egilgan (3 yuzli), aks holda tekis (1 yuzli)"""
    P = []; Q = []; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); hw = np.broadcast_to(hw, len(C))
    for c, n, w, l, h in zip(C, Nn, Wd, L, hw):
        x = U[0] + l * U[2]
        if three: P.append([c - w * h - n * th, c - w * h * .84 + n * th, c + w * h * .84 + n * th, c + w * h - n * th]); Q.append([(x, U[1] + 2), (x, U[1] + 6), (x, U[3] - 6), (x, U[3] - 2)])
        else: P.append([c - w * h + n * th, c + w * h + n * th]); Q.append([(x, U[1] + 2), (x, U[3] - 2)])
    M.grid(P, Q)
def wide(C, Nn): T = np.gradient(np.asarray(C), axis=0); W = np.cross(Nn, T); return W / np.linalg.norm(W, axis=1)[:, None]
def tassel(M, p, L, r, n=4): lathe(M, [(.001, 0), (r * .55, -.006), (r * .42, -.016), (r, -L * .6), (r * 1.05, -L), (.001, -L * .97)], n, (516, 806, 764, 1018), np.asarray(p, float))
TAS, LEA, MET, REIN = (0, 702, 900, 754), (0, 757, 700, 791), (4, 1020, 252, 804), (262, 806, 330, 1018); MS = []
# ================= EGAR =================
M = Mesh('egar__egar'); FC = .035                                              # egar markazi (f)
def drape(f0, f1, bot, nf, na, off, U, rim):
    """ot ustiga tashlangan mato: tepadan tanaga yopishadi, eng keng joydan pastda tik osiladi"""
    P = np.zeros((nf, na, 3)); half = na // 2
    for i, x in enumerate(np.linspace(0, 1, nf)):
        f = f0 + (f1 - f0) * x; an = np.radians(np.linspace(90, -48, 70)); O = np.tile(V3(f, 0, 1.17), (70, 1)); D = np.stack([0 * an, np.cos(an), np.sin(an)], 1); r = trace(O, D, .55, off)
        L = O + D * r[:, None]; L[0, 1] = 0; s_ = np.maximum.accumulate(L[:, 1]); s_ = np.convolve(np.pad(s_, 4, mode='edge'), np.ones(9) / 9, 'valid'); s_[0] = 0; L[:, 1] = np.maximum(s_, L[:, 1]); cor = bot + .035 * abs(2 * x - 1) ** 5
        k = np.nonzero(L[:, 2] < cor)[0]; k = k[0] if len(k) else 69; L = L[:k + 1]; q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); t = np.linspace(0, q[-1], half + 1)
        row = np.stack([np.interp(t, q, L[:, j]) for j in range(3)], 1); P[i, half:] = row; P[i, :half + 1] = (row * [1, -1, 1])[::-1]
    G = [[(U[0] + (U[2] - U[0]) * j / (na - 1), U[1] + (U[3] - U[1]) * (1 - i / (nf - 1))) for j in range(na)] for i in range(nf)]; M.grid(P, G)
    ring = [(i, 0) for i in range(nf)] + [(nf - 1, j) for j in range(1, na)] + [(i, na - 1) for i in range(nf - 2, -1, -1)] + [(0, j) for j in range(na - 2, -1, -1)]
    def inn(i, j): q = P[i, j].copy(); c = V3(q[0] * .96 + FC * .04, 0, 1.17); d_ = c - q; return q + d_ / np.linalg.norm(d_) * rim
    M.grid([[P[i, j] for i, j in ring], [inn(i, j) for i, j in ring]], [[(U[0] + 3 + 2 * (k % 2), U[1] + 3) for k in range(len(ring))], [(U[0] + 3 + 2 * (k % 2), U[1] + 8) for k in range(len(ring))]], flip=False); return P
CL = drape(-.300, .305, 1.035, 5, 11, .019, (4, 436, 1020, 4), .020)
TQ = drape(-.215, .262, 1.150, 4, 9, .031, (4, 697, 508, 443), .016)
top = lambda f, s: 1.17 + 0 * f + float(trace(V3(f, s, 1.17)[None], V3(0, 0, 1), .6, .034)[0])           # to'qim ustidagi balandlik
# yog'och egar: ikki yon taxta va o'rindiq chuquri bitta egri sirt
fs, sn_ = np.array([-.205, -.150, -.06, .06, .165, .235]), np.linspace(-1, 1, 7); P = []; Q = []
for i, f in enumerate(fs):
    hw = np.interp(f, fs, [.150, .168, .172, .168, .160, .140]); mid = np.interp(f, fs, [1.590, 1.556, 1.530, 1.529, 1.565, 1.610]); row = []; rq = []
    for x in sn_: b = top(f, x * hw) + .008; row.append(V3(f, x * hw, max(b, mid - .085 * abs(x) ** 2.6) if abs(x) < .99 else b - .012)); rq.append((896 + x * 124, 570 - (f - .015) * 560))
    P.append(row); Q.append(rq)
M.grid(P, Q); SEAT = P
e = [P[i][0] for i in range(6)] , [P[i][-1] for i in range(6)]
for g, ed in ((-1, e[0]), (1, e[1])):                                               # yon taxta: o'rindiqdan pastga chiqib turgan yog'och
    lo = [V3(q[0] * 1.04, g * (abs(q[1]) + .052), top(q[0], min(abs(q[1]) + .046, .225)) - .004) for q in ed]; ot_ = [q + V3(0, 0, -.022) for q in lo]
    M.grid([ed, lo, ot_], [[(520 + 48 * i, y) for i in range(6)] for y in (520, 600, 690)], flip=g > 0)
def arch(sec, U):
    """tik qosh: (yarim en, balandlik, f, yarim qalinlik) kesimlari, chapdan o'ngga yoy"""
    F_ = []; B_ = []; 
    for (s, z, f, t) in sec: F_.append(V3(f + t, s, z)); B_.append(V3(f - t, s, z))
    return F_, B_
def bow(out, inn, U0, flip=False):
    """qosh (yoy taxta): tashqi va ichki qirra nuqtalari (s, z, f), qalinligi 2t"""
    n = len(out); t = .017; A = [V3(f + t * q, s, z) for s, z, f, q in out]; B = [V3(f - t * q, s, z) for s, z, f, q in out]; Ci = [V3(f + t, s, z) for s, z, f, q in inn]; Di = [V3(f - t, s, z) for s, z, f, q in inn]
    x = lambda y: [(520 + 240 * k / (n - 1), y) for k in range(n)]; M.grid([Ci, A, B, Di], [x(664), x(540), x(476), x(600)], flip=flip)
ang_ = np.radians([8, 30, 52, 72, 90, 108, 128, 150, 172])
bt = [top(.262, s) for s in (.165, .11, .055)]
# old qosh: baland, uchi yumaloq, sal oldinga engashgan
out = [(.178, bt[0] - .012, .238, 1), (.158, 1.555, .240, 1), (.112, 1.620, .250, 1), (.058, 1.672, .262, 1), (.046, 1.715, .276, 1.25), (.036, 1.746, .288, 1.5), (0, 1.760, .292, 1.6)]; out = out + [(-s, z, f, q) for s, z, f, q in out[-2::-1]]
tf = [top(.250, s) for s in (.142, .120, .080, .040, 0)]; print('old qosh tagi', np.round(tf, 3)); inn_ = [(.142, tf[0] - .006, .236, 1), (.120, tf[1] - .002, .238, 1), (.080, tf[2] + .008, .244, 1), (.040, tf[3] + .014, .250, 1), (.028, tf[3] + .018, .252, 1), (.014, tf[4] + .018, .252, 1), (0, tf[4] + .018, .252, 1)]; inn_ = inn_ + [(-s, z, f, q) for s, z, f, q in inn_[-2::-1]]
bow(out, inn_, 0)
# orqa qosh: past, keng
bb = top(-.205, .150); out = [(.205, bb - .014, -.200, 1), (.196, 1.545, -.216, 1), (.150, 1.602, -.232, 1), (.080, 1.630, -.242, 1), (0, 1.638, -.246, 1)]; out = out + [(-s, z, f, q) for s, z, f, q in out[-2::-1]]
tb = [top(-.205, s) for s in (.160, .140, .105, .055, 0)]; print('orqa qosh tagi', np.round(tb, 3)); inn_ = [(.160, tb[0] - .008, -.200, 1), (.140, tb[1] - .002, -.202, 1), (.105, tb[2] + .004, -.206, 1), (.055, tb[3] + .012, -.210, 1), (0, tb[4] + .014, -.212, 1)]; inn_ = inn_ + [(-s, z, f, q) for s, z, f, q in inn_[-2::-1]]
bow(out, inn_, 0)
# qorin tasmasi (ayil)
fa = .175; a = np.radians(np.linspace(-28, -152, 9)); D = np.stack([0 * a, np.cos(a), np.sin(a)], 1); O = np.tile(V3(fa, 0, 1.14), (9, 1)); r = trace(O, D, .6, .004); C = O + D * r[:, None]; C[0] = V3(fa, abs(TQ[2, -1, 1]) + .001, 1.165); C[-1] = C[0] * [1, -1, 1]; strip(M, C, D, np.tile(V3(-1, 0, 0), (9, 1)), .030, .004, TAS, False)
# ko'krak tasmasi (o'mildiriq) va popuklari
tt = np.linspace(0, 1, 7); half = [V3(.255, .225, 1.345), V3(.40, .240, 1.300), V3(.52, .235, 1.255), V3(.625, .200, 1.215), V3(.700, .130, 1.185), V3(.745, .060, 1.170), V3(.760, 0, 1.165)]
C = []; Nn = []                                                                 # yelka oldinga siljiydi, shuning uchun u yerda tasma teridan uzoqroq
for q, of_ in zip(half, (.016, .030, .036, .036, .030, .020, .016)): c0 = V3(min(q[0], .45), 0, q[2]); d_ = q - c0; d_ /= np.linalg.norm(d_); r = trace(c0[None], d_[None], .6, of_)[0]; C.append(c0 + d_ * r); Nn.append(d_)
C = np.array(C); Nn = np.array(Nn); C[-1, 1] = 0; CC = np.concatenate([C, (C * [1, -1, 1])[-2::-1]]); NN = np.concatenate([Nn, (Nn * [1, -1, 1])[-2::-1]]); W_ = np.tile(V3(0, 0, 1.), (13, 1)); W_[0] = W_[-1] = V3(.3, 0, .95); strip(M, CC, NN, W_, .021, .004, TAS)
for k, L, r in ((3, .085, .016), (6, .105, .020), (9, .085, .016)): tassel(M, CC[k] + NN[k] * .014 + V3(0, 0, -.012), L, r)
# uzangi: tasma, halqa, tovon taxtasi. Chavandozli egarda uzangi minish klipidagi oyoq ostida (ball of foot: o'rindiqdan 0,427 yonda, 0,25 oldinda, tovon 28 daraja tashqariga),
# chavandozsiz egarda tasma tik osiladi
def stirrups(M, FT, yw, md_out):
    for g in (1, -1):
        A = V3(.120, g * .222, 1.405); c = FT * [1, g, 1]; e_f = V3(np.cos(yw), g * np.sin(yw), 0); e_s = V3(-np.sin(yw), g * np.cos(yw), 0); up_ = V3(0, 0, 1)
        B_ = c + up_ * .164; md = (A + B_) / 2 + V3(0, g * md_out, 0); path = np.array([A, md, B_]); nn = V3(0, g, .30); nn /= np.linalg.norm(nn); wd = V3(1, 0, 0) * g
        M.grid([[p - wd * .017 + nn * .003, p + wd * .017 + nn * .003, p + wd * .017 - nn * .003, p - wd * .017 - nn * .003, p - wd * .017 + nn * .003] for p in path], [[(10 + 260 * k, y) for y in (758, 790, 790, 758, 758)] for k in range(3)])
        ph = np.radians(np.linspace(-62, 242, 9)); tube_m(M, [c + e_s * .066 * np.cos(x) * (1.06 if np.sin(x) < 0 else 1) + up_ * (.070 + .092 * np.sin(x)) for x in ph], .0068, 3, MET, up=e_f, cap=False)
        lz = .070 + .092 * np.sin(ph[0]); M.grid([[c + e_f * f + e_s * y + up_ * (lz + z) for f, z in ((-.034, 0), (.034, 0), (.026, -.012), (-.026, -.012), (-.034, 0))] for y in (-.040, .040)], [[(10 + 40 * j, 850 + 100 * i) for j in range(5)] for i in range(2)])
import copy
M2 = copy.deepcopy(M); M2.name = 'egar_bosh__egar'
stirrups(M, hk.ORINDIQ + V3(.250, .427, -.551), np.radians(27.6), .010); stirrups(M2, V3(.125, .318, 1.025), 0., .020); MS.append(M2)
MS.append(M)
# ================= YUGAN =================
M = Mesh('yugan__yugan'); hs = ('yer', 'kokil', 'quloq', 'yol', 'qovoq'); hd = lambda x, v, s=0.: shakl.H(x, v, s); ax = hd(.1, 0) - hd(0, 0); ax /= np.linalg.norm(ax); up = hd(0, .1) - hd(0, 0); up /= np.linalg.norm(up)
def ringh(cx, cv, tilt, a0, a1, n, hw, U, off=.003, three=True, skip=hs, closed=False):
    """bosh atrofidagi tasma: a burchak tepadan (0) yon tomonga"""
    o = hd(cx, cv); u1 = up * np.cos(tilt) + ax * np.sin(tilt); w = ax * np.cos(tilt) - up * np.sin(tilt); a = np.radians(np.linspace(a0, a1, n)); D = np.cos(a)[:, None] * u1 + np.sin(a)[:, None] * V3(0, 1, 0)
    r = trace(np.tile(o, (n, 1)), D, .26, off, skip); q = np.concatenate([[r[-2] if closed else r[0]], r, [r[1] if closed else r[-1]]]); r = np.maximum(r, np.convolve(q, [.25, .5, .25], 'valid')); C = o + D * r[:, None]; strip(M, C, D, np.tile(-w, (n, 1)), hw, .0042, U, three); return C
ringh(.355, -.002, 0., 0, 360, 9, .0115, TAS, closed=True)                                 # burun tasmasi
CH = ringh(.030, -.030, -.30, -70, 70, 7, .0115, TAS)                                     # ensa: quloq orqasidan yonoqqa
ringh(.074, -.010, .12, -86, 86, 7, .0105, TAS, .005)                                        # peshona tasmasi
ringh(.075, -.020, -.42, 82, 278, 7, .0070, LEA, .003, False)                               # tomoq tasmasi
BIT = hk.SUVLUQ
for g in (1, -1):
    # yonoq tasmasi: ensa tasmasining uchidan burun tasmasi orqali suvluqqa
    p0 = CH[-1 if g > 0 else 0]; h0 = shakl.head_local(p0[None])[0]; xs = [h0[0] + .004, .085, .165, .270, .370, .462]; vs = [h0[2] + .008, -.018, -.046, -.058, -.053, -.042]; O = np.array([hd(x, v) for x, v in zip(xs, vs)]); r = trace(O, V3(0, g, 0), .2, .003, hs); C = O + V3(0, g, 0) * r[:, None]
    tg = np.gradient(C, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; wd = np.cross(np.tile(V3(0, g, 0), (6, 1)), tg); strip(M, C, np.tile(V3(0, g, 0), (6, 1)), wd, .0100, .0042, TAS)
    bc = hd(.468, -.050, 0) + V3(0, g * (abs(C[-1, 1]) + .008), 0); an = np.linspace(0, 2 * PI, 7); tube_m(M, [bc + .024 * (np.cos(x) * ax + np.sin(x) * up) for x in an], .0050, 3, MET, up=V3(0, 1, 0), cap=False); BS = abs(bc[1])
    tassel(M, C[1] + V3(0, g * .012, -.010), .080, .013)
fr = hd(.092, 0); r = trace(fr[None], up[None], .2, .004, ('yer',))[0]; tassel(M, fr + up * (r + .010), .095, .014, 5)
MS.append(M)
# ================= JILOV =================
M = Mesh('jilov__jilov'); T0 = hk.TIZGIN; B0 = BIT * [1, 0, 1]
for g in (1, -1):
    pts = [(1.0, BS + .003, -.010), (.86, .092, -.026), (.68, .112, -.040), (.50, .110, -.036), (.32, .088, -.012), (.16, .060, .028), (.06, .040, .040), (0, .012, .006)]
    pth = [T0 + (B0 - T0) * k + V3(0, g * s, z) for k, s, z in pts]; tube_m(M, pth, .0072, 3, REIN, up=V3(0, 0, 1), cap=False)
lathe(M, [(.001, .016), (.016, .004), (.013, -.014), (.001, -.018)], 4, REIN, T0 + V3(.004, 0, .010))
MS.append(M)
# ================= BO'YIN TUMORI =================
M = Mesh('tumor__boyinbog'); o = hk.B['boyinbog'][1]; q = hk.B['boyin2'][2] - hk.B['boyin2'][1]; d = q / np.linalg.norm(q) + V3(-.03, 0, .06); d /= np.linalg.norm(d); e1 = V3(d[2], 0, -d[0]); a = np.radians(np.linspace(0, 360, 11)); Da = np.cos(a)[:, None] * e1 + np.sin(a)[:, None] * V3(0, 1, 0)
r = trace(np.tile(o, (11, 1)), Da, .36, .006, ('yer', 'yol')); r[5] = max(r[5], trace(o[None], Da[5][None], .40, .004)[0]); r = np.maximum(r, np.convolve(np.pad(r[:-1], 1, mode='wrap'), [.2, .6, .2], 'valid')[np.r_[0:10, 0]]) + .005; C = o + Da * r[:, None]; strip(M, C[::-1], Da[::-1], np.tile(d, (11, 1)), .017, .0045, TAS)
c = C[0] + e1 * .012; dn = V3(0, 0, -1); tr = [c + V3(.004, 0, -.008), c + V3(.016, .044, -.078), c + V3(.016, -.044, -.078)]; bk = [x - V3(.014, 0, 0) for x in tr]; TU = [(896, 818), (992, 988), (800, 988)]
M.add(tr + bk, [[0, 1, 2], [3, 5, 4], [0, 3, 4], [0, 4, 1], [1, 4, 5], [1, 5, 2], [2, 5, 3], [2, 3, 0]], [TU, [TU[0], TU[2], TU[1]]] + [[(776, 806), (790, 806), (790, 816)]] * 6)
for y, L in ((-.036, .075), (0, .105), (.036, .075)): tassel(M, c + V3(.010, y, -.078), L, .0135)
MS.append(M)
# ---------- Blender, eksport ----------
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; to = lambda v: Vector((float(v[1]), float(-v[0]), float(v[2])))
mat = bpy.data.materials.new('anjom'); mat.use_nodes = True; nt = mat.node_tree; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = 1; bs.inputs['Metallic'].default_value = 0; bs.inputs['Specular IOR Level'].default_value = 0
ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(OUT + 'anjom.png'); nt.links.new(ti.outputs[0], bs.inputs['Base Color']); mat.use_backface_culling = True; tot = 0
for M in MS:
    bn = M.name.split('__')[1]; o = hk.B[bn][1]; V_ = [to(q - o) for q in M.v]
    if bn == 'jilov': Rb = bpy.types.Bone.MatrixFromAxisRoll(to(hk.B[bn][2] - o).normalized(), 0.).transposed(); V_ = [Vector((q.x, -q.z, q.y)) for q in (Rb @ v0 for v0 in V_)]     # suyak o'qlari (x, y, z) -> Godot
    me = bpy.data.meshes.new(M.name); me.from_pydata(V_, [], M.f); me.uv_layers.new(name='uv').uv.foreach_set('vector', np.array([(x / 1024, 1 - y / 1024) for t in M.uv for x, y in t], np.float32).reshape(-1))
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces)
    seen = set(); cn = to(-o)                                                     # yopiq bo'lakda hajm bo'yicha, ochiq matoda ot o'qidan tashqariga qaratamiz
    for f0 in bm.faces:
        if f0 in seen: continue
        st = [f0]; seen.add(f0); isl = []
        while st:
            x = st.pop(); isl.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y not in seen: seen.add(y); st.append(y)
        c = sum((x.calc_center_median() * x.calc_area() for x in isl), Vector()) / max(sum(x.calc_area() for x in isl), 1e-9); vol = sum((x.calc_center_median() - c).dot(x.normal) * x.calc_area() for x in isl)
        if vol < 0: bmesh.ops.reverse_faces(bm, faces=isl)
    bm.normal_update(); bm.to_mesh(me); bm.free(); me.shade_smooth()
    ob = bpy.data.objects.new(M.name, me); ob.location = to(o) if bn != 'jilov' else (0, 0, 0); sc.collection.objects.link(ob); me.materials.append(mat); me.set_sharp_from_angle(angle=np.radians(52)); tot += len(me.polygons) * (M is not M2); print(M.name, len(me.polygons))
print('jami (bitta otda ko\'rinadigani)', tot)
bpy.ops.export_scene.gltf(filepath=OUT + 'anjom.glb', export_format='GLB', export_yup=True, export_normals=True, export_animations=False, export_apply=False); print('GLB', os.path.getsize(OUT + 'anjom.glb') // 1024, 'KB')
