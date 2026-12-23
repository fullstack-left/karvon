"""Ot skeleti va harakatlari: sof hisob (numpy). Tayanch oyoq f-u tekisligida teskari kinematika bilan, uchish davri
bo'g'im burchaklari bilan (yerdan uzilish va qo'nish burchaklariga silliq ulanadi).
Suyak: nom -> (ota, bosh nuqta (f,s,u), uchi (f,s,u), deform). Burchak: soat miliga teskari musbat (tumshuq tepaga)."""
import numpy as np
from functools import lru_cache
import shakl
FPS = 30
B = {}
def _b(n, ota, a, b, d=True): B[n] = (ota, np.array(a, float), np.array(b, float), d)
H = shakl.H
_b('ildiz', None, (0, 0, 0), (0, 0, .3), False)
_b('kokrak', 'ildiz', (-.10, 0, 1.30), (.40, 0, 1.30)); _b('tos', 'kokrak', (-.24, 0, 1.36), (-.66, 0, 1.31))
_b('boyin1', 'kokrak', (.500, 0, 1.300), (.660, 0, 1.535)); _b('boyin2', 'boyin1', (.660, 0, 1.535), (.775, 0, 1.745)); _b('boyin3', 'boyin2', (.775, 0, 1.745), (.890, 0, 1.980))
_b('bosh', 'boyin3', (.890, 0, 1.980), H(.56, 0)); _b('jag', 'bosh', H(.105, -.030), H(.54, -.075))
_b('dum1', 'tos', (-.715, 0, 1.375), (-.842, 0, 1.215)); _b('dum2', 'dum1', (-.842, 0, 1.215), (-.862, 0, .92)); _b('dum3', 'dum2', (-.862, 0, .92), (-.846, 0, .51))
OLD = ('kurak_', 'yelka_', 'bilak_', 'oldkaft_', 'oldbaqay_', 'oldtuyoq_'); ORQA = ('son_', 'boldir_', 'orqakaft_', 'orqabaqay_', 'orqatuyoq_')
OJ = [(.375, .100, 1.430), (.635, .135, 1.075), (.425, .150, .885), (.443, .136, .452), (.437, .133, .172), (.487, .133, .068), (.567, .133, 0)]
HJ = [(-.545, .115, 1.175), (-.345, .155, .905), (-.700, .130, .560), (-.688, .130, .176), (-.638, .130, .068), (-.560, .130, 0)]
for k, g in (('L', 1), ('R', -1)):
    _b('quloq_' + k, 'bosh', H(-.004, .086, g * .052), H(-.078, .200, g * .060))
    for nm, J, o in ((OLD, OJ, 'kokrak'), (ORQA, HJ, 'tos')):
        for i, n in enumerate(nm): _b(n + k, o if i == 0 else nm[i - 1] + k, np.array(J[i]) * (1, g, 1), np.array(J[i + 1]) * (1, g, 1))
# ushlagichlar (deform emas), o'qlari Godot dunyosi bilan bir xil
ORINDIQ = np.array([.050, 0, 1.540]); TIZGIN = np.array([.300, 0, 1.758]); SUVLUQ = H(.468, -.050)      # TIZGIN: egar qoshi ustidagi tugun, SUVLUQ: og'iz burchagi halqasi
for n, o, p in (('orindiq', 'kokrak', ORINDIQ), ('egar', 'kokrak', (.050, 0, 1.30)), ('boyinbog', 'boyin2', (.722, 0, 1.645)), ('yugan', 'bosh', (.890, 0, 1.980))): _b(n, o, p, np.array(p, float) + (0, 0, .08), False)
_b('jilov', 'kokrak', TIZGIN, SUVLUQ * (1, 0, 1), False)             # bosh qimirlasa cho'zilib-qisqaradi: ikki uchi doim joyida
ORDER = list(B); LIMBS = ('LH', 'LF', 'RH', 'RF')
R_ = lambda th, v: np.array([v[0] * np.cos(th) - v[1] * np.sin(th), v[0] * np.sin(th) + v[1] * np.cos(th)])
ang = lambda v: np.arctan2(v[1], v[0]); rad = np.radians
def rot(pitch=0., yaw=0., roll=0.):
    """dunyo burilishi (f,s,u): pitch>0 tumshuq tepaga, yaw>0 chapga, roll>0 chap yon tepaga"""
    c, s = np.cos(pitch), np.sin(pitch); P = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
    c, s = np.cos(yaw), np.sin(yaw); Y = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    c, s = np.cos(roll), np.sin(roll); X = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    return Y @ X @ P
OV = [np.array(OJ[i + 1])[[0, 2]] - np.array(OJ[i])[[0, 2]] for i in range(6)]; HV = [np.array(HJ[i + 1])[[0, 2]] - np.array(HJ[i])[[0, 2]] for i in range(5)]
viol = []
class Pose:
    """bitta kadr: har suyakning dunyodagi burilishi (3x3), siljish va cho'zilish"""
    def __init__(s): s.R = {n: np.eye(3) for n in B}; s.t = {}; s.pos = {}; s.sc = {}
    def fk(s, only=None):
        for n in only or ORDER:
            o, a, _, _ = B[n]; s.pos[n] = (a if o is None else s.pos[o] + s.R[o] @ (a - B[o][1])) + s.t.get(n, 0)
        return s.pos
    def tip(s, n): return s.pos[n] + s.R[n] @ (B[n][2] - B[n][1])
def smooth(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def bump(x, a, b): return np.sin(np.pi * np.clip((x - a) / (b - a), 0, 1)) ** 2
def peak(x, m, a=1.6, b=1.6):
    """0..1 oralig'ida, m da cho'qqisi 1 bo'lgan silliq do'nglik"""
    x = np.clip(x, 0, 1); y = x / m if x < m else (1 - x) / (1 - m); return np.sin(np.pi / 2 * y) ** (a if x < m else b)
def herm(a0, d0, a1, d1, x): return (2 * x ** 3 - 3 * x ** 2 + 1) * a0 + (x ** 3 - 2 * x ** 2 + x) * d0 + (3 * x ** 2 - 2 * x ** 3) * a1 + (x ** 3 - x ** 2) * d1
def keys(t, ks):
    T = [k[0] for k in ks]; V = np.array([np.atleast_1d(k[1]) for k in ks], float)
    i = int(np.clip(np.searchsorted(T, t) - 1, 0, len(T) - 2)); r = V[i] + (V[i + 1] - V[i]) * smooth((t - T[i]) / (T[i + 1] - T[i])); return r if len(r) > 1 else r[0]
# ---------- oyoqlar ----------
def two(S, a, w, F, side, nm=''):
    d = F - S; D = np.linalg.norm(d); la, lw = np.linalg.norm(a), np.linalg.norm(w); D2 = np.clip(D, abs(la - lw) + 1e-3, la + lw - 1e-3)
    if abs(D2 - D) > 1e-9: viol.append((nm, D - D2))
    al = np.arccos(np.clip((la * la + D2 * D2 - lw * lw) / (2 * la * D2), -1, 1)); th = ang(d) + side * al; E = S + la * np.array([np.cos(th), np.sin(th)]); return th - ang(a), ang(F - E) - ang(w)
def hock(sg): return np.where(sg > 0, .92 * sg, .60 * sg)            # tizza qopqog'i bukilsa, sakrash bo'g'ini ham bukiladi (reciprocal apparatus)
_sg = np.linspace(rad(-52), rad(125), 240); _D = np.array([np.linalg.norm(HV[0] + R_(-q, HV[1]) + R_(-q + float(hock(q)), HV[2])) for q in _sg])
def hind_ik(S, F, nm=''):
    d = F - S; D = np.linalg.norm(d)
    if D > _D[0] or D < _D[-1]: viol.append((nm, D - np.clip(D, _D[-1], _D[0])))
    q = np.interp(-D, -_D, _sg); v = HV[0] + R_(-q, HV[1]) + R_(-q + float(hock(q)), HV[2]); return ang(d) - ang(v), q
def wrap(a): return (a + np.pi) % (2 * np.pi) - np.pi
def stance(P, limb, toe, pt, pa, sc=0., gl=0.):
    """tayanch: tuyog' uchi (f,s,u) aniq joyida; pt tuyog', pa baqay burchagi. Burchaklar ro'yxati va yon og'ishini qaytaradi"""
    k, old = limb[0], limb[1] == 'F'; nm = [n + k for n in (OLD if old else ORQA)]; toe = np.asarray(toe, float); aim = toe[[0, 2]].copy(); lean = 0.
    if old: P.t[nm[0]] = np.array([gl, 0, 0]); P.R[nm[0]] = P.R['kokrak'] @ rot(sc)
    for it in range(7):
        P.fk(['ildiz', 'kokrak', 'tos'] + nm); V = OV if old else HV; F = aim - R_(pt, V[-1]) - R_(pa, V[-2])
        if old: S = P.pos[nm[1]][[0, 2]]; a, b = two(S, OV[1], OV[2] + OV[3], F, -1, nm[1]); A = [sc, a, b, b, pa, pt]
        else: S = P.pos[nm[0]][[0, 2]]; a, q = hind_ik(S, F, nm[0]); A = [a, q, pa, pt]
        put(P, limb, A, lean, True); P.fk(nm); e = toe - P.tip(nm[-1]); aim += e[[0, 2]]; lean += e[1] / max(S[1], .3)
    return np.array([wrap(q) for q in A]), lean
def put(P, limb, A, lean, flat=False):
    k, old = limb[0], limb[1] == 'F'; L = rot(0, 0, lean)
    if old: P.R['kurak_' + k] = P.R['kokrak'] @ rot(A[0]); an = A[1:]; nm = OLD[1:]
    else: ps, q = A[0], A[1]; tb = ps - q; an = [ps, tb, tb + float(hock(q)), A[2], A[3]]; nm = ORQA
    for n, a in zip(nm, an): P.R[n + k] = L @ rot(a)
    if flat: P.R[nm[-1] + k] = rot(an[-1])
class Gait:
    """bir yurish turi. off: har oyoqning qo'nish fazasi; body(ph) tanani, gavda egilishini beradi"""
    kot = 0.                              # tayanch kadrda tuyog' balandligi: tez yurishda ikki kadr orasida oyoq shuncha pastga tushadi
    def __init__(s, **k): s.__dict__.update(k)
    def params(s, limb):
        old = limb[1] == 'F'; g = 1 if limb[0] == 'L' else -1; return old, g, s.duF if old else s.duH, s.off[limb]
    def solve(s, limb, ph):
        """tayanch fazasidagi burchaklar"""
        old, g, du, off = s.params(limb); x = ((ph - off + 1e-9) % 1.0) / du; x = min(x, 1.0); tr = s.v * s.T * du
        toe = ((s.xF if old else s.xH) + tr * (.5 - x), g * (s.sF if old else s.sH), s.kot); xh = s.xh; h = np.clip((x - xh) / (1 - xh), 0, 1); hl = s.heel * (1. if old else .92)
        pt = -hl * h ** 1.7; sink = s.sink * (1. if old else .85); pa = sink * np.sin(np.pi * np.clip(x / .92, 0, 1)) ** .8 * (1 - h) - hl * .80 * h ** 1.25
        P = s.body(ph); return stance(P, limb, toe, pt, pa, s.scap * (1 - 2 * x) if old else 0., s.glide * (1 - 2 * x) if old else 0.)
    @lru_cache(None)
    def ends(s, limb):
        old, g, du, off = s.params(limb); e = 1e-3; f = lambda p: s.solve(limb, off + p)
        (a0, l0), (a0_, _), (a1, l1), (a1_, _) = f(du - 1e-7), f(du - e), f(0.), f(e); k = (1 - du) / e * s.kd; return a0, (a0 - a0_) * k, a1, (a1_ - a1) * k, l0, l1
    def apply(s, P, limb, ph):
        old, g, du, off = s.params(limb); p = (ph - off) % 1.0; k = limb[0]
        if p <= du + 1e-6:
            A, l = s.solve(limb, ph); x = p / du
            if old: P.t['kurak_' + k] = np.array([s.glide * (1 - 2 * x), 0, 0])
            put(P, limb, A, l, True); return
        x = (p - du) / (1 - du); a0, d0, a1, d1, l0, l1 = s.ends(limb); h = herm(a0, d0, a1, d1, x); lean = l0 + (l1 - l0) * smooth(x)
        if old:
            sc = s.scap * (-1 + 2 * smooth(x / .85)) ; P.t['kurak_' + k] = np.array([s.glide * (-1 + 2 * smooth(x / .9)), 0, 0]); w = s.F
            ye = h[1] + w['yel'] * peak(x, w.get('my', .5)); bi = h[2] + w['bil'] * peak(x, w.get('mb', .62)); ka = bi - w['tiz'] * peak(x, w.get('mt', .42), 1.3, w.get('tb', 1.7))
            i, base = 4, ka; A = [sc, ye, bi, ka]
        else:
            w = s.H_; ps = h[0] + w['son'] * peak(x, w.get('ms', .6)); q = h[1] + w['tiz'] * peak(x, w.get('mt', .45), 1.3, w.get('tb', 1.7)); i = 2; base = ps - q + float(hock(q)); A = [ps, q]
        c0 = a0[3] if old else a0[0] - a0[1] + float(hock(a0[1])); c1 = a1[3] if old else a1[0] - a1[1] + float(hock(a1[1])); y = smooth(x)
        r1 = (a0[i] - c0) * (1 - y) + (a1[i] - c1) * y - w['baq'] * peak(x, w.get('mk', .32), 1.2, w.get('kb', 2.6)); r2 = (a0[i + 1] - a0[i]) * (1 - y) + (a1[i + 1] - a1[i]) * y - w['tuy'] * peak(x, w.get('mk', .32), 1.2, w.get('kb', 2.6)) + w.get('uch', rad(8)) * peak(x, .86)
        A += [base + r1, base + r1 + r2]; put(P, limb, A, lean)
    def __call__(s, ph):
        P = s.body(ph); s.extra(P, ph)
        for l in LIMBS: s.apply(P, l, ph)
        return finish(P)
def trunk(df=0, ds=0, du=0, pitch=0, yaw=0, roll=0, tos=(0, 0, 0), piv=(-.02, 0, 1.15)):
    P = Pose(); piv = np.array(piv); R = rot(pitch, yaw, roll); h = B['kokrak'][1]; P.t['kokrak'] = piv + (df, ds, du) + R @ (h - piv) - h
    P.R['kokrak'] = R; P.R['tos'] = R @ rot(*tos)
    for n in ('orindiq', 'egar'): P.R[n] = R
    return P
def neck(P, pit, yaw=(0,) * 4, roll=(0,) * 4, jaw=0.):
    """dunyo burchaklari: boyin1..3, bosh (radian)"""
    for n, a, b, c in zip(('boyin1', 'boyin2', 'boyin3', 'bosh'), pit, yaw, roll): P.R[n] = rot(a, b, c)
    P.R['jag'] = P.R['bosh'] @ rot(-jaw); P.R['yugan'] = P.R['quloq_L'] = P.R['quloq_R'] = P.R['bosh']; P.R['boyinbog'] = P.R['boyin2']
def ears(P, l, r):
    """(oldinga burilish, yonga ochilish): musbat oldinga; manfiy orqaga yotqizadi"""
    for k, g, (a, b) in (('L', 1, l), ('R', -1, r)): P.R['quloq_' + k] = P.R['bosh'] @ rot(-a, -g * b, g * b * .5)
def tail(P, back=(0, 0, 0), side=(0, 0, 0)):
    """back: orqaga ko'tarilish (radian), side: yonga"""
    for n, a, b in zip(('dum1', 'dum2', 'dum3'), back, side): P.R[n] = P.R['tos'] @ rot(-a, 0, b)
def finish(P):
    P.fk(); H0 = B['jilov'][1]; v0 = B['jilov'][2] - H0; bit = P.pos['bosh'] + P.R['bosh'] @ (SUVLUQ * (1, 0, 1) - B['bosh'][1]); v = bit - P.pos['jilov']; l0, l1 = np.linalg.norm(v0), np.linalg.norm(v)
    a, b = P.R['kokrak'] @ v0 / l0, v / l1; c = np.cross(a, b); K = np.array([[0, -c[2], c[1]], [c[2], 0, -c[0]], [-c[1], c[0], 0]]); P.R['jilov'] = (np.eye(3) + K + K @ K / (1 + a @ b)) @ P.R['kokrak']; P.sc['jilov'] = l1 / l0
    return P
W2 = 2 * np.pi; cs = lambda x: np.cos(W2 * x); sn = lambda x: np.sin(W2 * x)
# ---------- yurish: 4 zarb, LH -> LF -> RH -> RF ----------
def walk_body(ph):
    c = ph - .30                                                             # c=0: chap orqa oyoq tayanch o'rtasi
    return trunk(df=.008 * cs(2 * c), ds=.016 * cs(c - .05), du=-.034 + .009 * cs(2 * c), pitch=rad(.9) * sn(2 * c + .1), yaw=rad(1.2) * sn(c), roll=rad(1.2) * cs(c - .02), tos=(rad(1.2) * sn(2 * c), rad(-2.2) * sn(c), rad(1.6) * cs(c)))
def walk_extra(P, ph):
    n1 = cs(2 * (ph - .15)); n2 = cs(2 * (ph - .21)); y = sn(ph - .30)      # bosh har oldingi oyoqda bir marta egiladi
    neck(P, [rad(-5) + rad(2.6) * n1, rad(-5) + rad(3.0) * n1, rad(-3) + rad(2.2) * n2, rad(2) - rad(2.2) * n2], [rad(-1) * y, rad(-1) * y, rad(-.6) * y, 0]); ears(P, (rad(3) * n2, rad(4)), (rad(-3) * n2, rad(4)))
    tail(P, (rad(3), rad(4) + rad(2) * n1, rad(5) + rad(4) * n2), (rad(3) * cs(ph - .35), rad(7) * cs(ph - .45), rad(11) * cs(ph - .57)))
WALK = Gait(v=1.70, T=30 / 30, duF=17 / 30, duH=18 / 30, off=dict(LH=0., LF=8 / 30, RH=.5, RF=23 / 30), xF=.515, xH=-.545, sF=.105, sH=.100, xh=.60, heel=rad(46), sink=rad(8), scap=rad(10), glide=.03, kd=.30, body=walk_body, extra=walk_extra,
            F=dict(yel=rad(-26), bil=rad(31), tiz=rad(51), baq=rad(20), tuy=rad(8), mt=.505, mb=.56, my=.72, tb=2.1), H_=dict(son=rad(8), tiz=rad(37), baq=rad(18), tuy=rad(8), mt=.54, tb=1.3))
# ---------- yelish: diagonal juftlik LH+RF, RH+LF ----------
def trot_body(ph):
    c = ph - .20; return trunk(df=.006 * sn(2 * c), ds=.008 * cs(c), du=-.034 - .026 * cs(2 * c), pitch=rad(.5) + rad(.6) * sn(2 * c), roll=rad(.8) * cs(c), yaw=rad(.8) * sn(c), tos=(rad(1.5) * sn(2 * c), rad(-1.6) * sn(c), rad(1.0) * cs(c)))
def trot_extra(P, ph):
    b = cs(2 * (ph - .26)); neck(P, [rad(1) + rad(1.2) * b, rad(1) + rad(1.4) * b, rad(-1) + rad(1.2) * b, rad(-3) - rad(1.2) * b]); ears(P, (rad(6), rad(2)), (rad(6), rad(2)))
    tail(P, (rad(14) + rad(3) * b, rad(20) + rad(5) * cs(2 * (ph - .33)), rad(24) + rad(8) * cs(2 * (ph - .40))), (rad(2) * cs(ph - .3), rad(4) * cs(ph - .4), rad(6) * cs(ph - .5)))
TROT = Gait(v=3.80, T=20 / 30, duF=.40, duH=.40, off=dict(LH=0., LF=.5, RH=.5, RF=0.), xF=.500, xH=-.530, sF=.108, sH=.102, xh=.60, heel=rad(46), sink=rad(15), scap=rad(10), glide=.022, kd=.28, kot=.0013, body=trot_body, extra=trot_extra,
            F=dict(yel=rad(-11), bil=rad(50), tiz=rad(94), baq=rad(33), tuy=rad(12), mt=.59, mb=.65, my=.42, tb=1.5), H_=dict(son=rad(12), tiz=rad(50), baq=rad(26), tuy=rad(10), mt=.52, tb=1.4))
# ---------- chopish (o'ng oyoqdan): LH, RH, LF, RF, keyin havoda ----------
def gal_body(ph): return trunk(df=.02 * cs(ph - .10), du=-.052 + .044 * cs(ph - .87), pitch=rad(-.5) + rad(4.6) * cs(ph - .03), roll=rad(1.2) * cs(ph - .2), yaw=rad(-1.5), tos=(rad(2) + rad(10.5) * cs(ph - .95), 0, 0))
def gal_extra(P, ph):
    a = cs(ph - .94); b = cs(ph - 1.00); neck(P, [rad(-13) + rad(6.5) * a, rad(-13) + rad(6) * a, rad(-9) + rad(4.5) * b, rad(9) + rad(3.5) * b], [rad(-1), 0, 0, 0], jaw=rad(2)); ears(P, (rad(-26), rad(-4)), (rad(-26), rad(-4)))
    tail(P, (rad(36) + rad(7) * cs(ph - .45), rad(52) + rad(10) * cs(ph - .60), rad(60) + rad(14) * cs(ph - .75)), (0, rad(3) * sn(ph), rad(5) * sn(ph - .1)))
GALLOP = Gait(v=10.0, T=15 / 30, duF=3 / 15, duH=4 / 15, off=dict(LH=0., RH=2 / 15, LF=5 / 15, RF=8 / 15), xF=.470, xH=-.525, sF=.085, sH=.085, xh=.50, heel=rad(56), sink=rad(22), scap=rad(13), glide=.035, kd=.22, kot=.0075, body=gal_body, extra=gal_extra,
            F=dict(yel=rad(24), bil=rad(40), tiz=rad(108), baq=rad(34), tuy=rad(12), mt=.44, mb=.60), H_=dict(son=rad(22), tiz=rad(68), baq=rad(30), tuy=rad(12), mt=.45, ms=.60))
# ---------- turish ----------
TF, TH = .567, -.560
def stand(P, lift=None, rest=(0., 0.)):
    """hamma oyoq yerda. rest: (chap, o'ng) orqa oyoq bo'shashgani 0..1; lift: oldingi oyoq uchun (oyoq, burchaklar)"""
    for i, (l, g) in enumerate((('LH', 1), ('RH', -1))):
        r = rest[i]; A, ln = stance(P, l, (TH + .070 * r, g * .130, .034 * np.sin(np.pi * r) * (1 if 0 < r < 1 else 0)), rad(-42) * r, rad(-24) * r); put(P, l, A, ln, True)
    for l, g in (('LF', 1), ('RF', -1)):
        A, ln = stance(P, l, (TF, g * .133, 0), 0., 0.)
        if lift and l in lift: A = A + lift[l]; put(P, l, A, ln)
        else: put(P, l, A, ln, True)
def idle(t):
    """nafas, quloq, dum, boshni burish; o'rtada chap orqa oyoqni bo'shatadi"""
    a = t; r = smooth((t - .20) / .10) * (1 - smooth((t - .72) / .10)); br = sn(2 * a)
    P = trunk(ds=-.030 * r + .004 * sn(a), du=-.004 + .003 * br - .010 * r, roll=rad(-.8) * r, pitch=rad(.25) * br, tos=(rad(.6) * r, 0, rad(-4.0) * r))
    y = keys(t, [(0, 0), (.30, 0), (.40, 1), (.56, 1), (.68, -.35), (.80, -.35), (.92, 0), (1, 0)]); d = sn(2 * a + .15); lo = keys(t, [(0, 0), (.16, 0), (.34, 1), (.74, 1), (.92, 0), (1, 0)])
    neck(P, [rad(.7) * br - rad(4) * lo, rad(.9) * br - rad(4.5) * lo, rad(.8) * d - rad(3) * lo, rad(1.0) * d + rad(1) * lo], [rad(2) * y, rad(6) * y, rad(12) * y, rad(20) * y], [0, 0, rad(-1) * y, rad(-3) * y])
    e = lambda q: sum(bump(t, x, x + .05) * m for x, m in q); ears(P, (rad(8) - rad(48) * e([(.06, 1), (.47, .9), (.86, .7)]), rad(3) + rad(26) * e([(.06, .6), (.47, .8)])), (rad(8) - rad(48) * e([(.13, .8), (.60, 1)]), rad(3) + rad(26) * e([(.60, .8)])))
    s = lambda q, o=0.: sum(bump(t, x + o, x + o + .16) * m for x, m in q); sw = [(.10, 1.), (.20, -.8), (.55, -1.), (.64, .8)]
    tail(P, (rad(3) * abs(s(sw)), rad(6) * abs(s(sw, .02)), rad(10) * abs(s(sw, .04))), (rad(14) * s(sw) + rad(1.5) * sn(a), rad(26) * s(sw, .02) + rad(2.5) * sn(a - .1), rad(36) * s(sw, .04) + rad(3.5) * sn(a - .2)))
    stand(P, rest=(r, 0)); return finish(P)
# ---------- hurkish: silkinib orqaga tortiladi, bosh ko'tariladi, o'ng oldingi oyoq bilan yer tepadi ----------
def spook(t):
    j = keys(t, [(0, 0), (.09, 1), (.20, .80), (.42, .70), (.62, .55), (.80, .25), (1, 0)]); sh = sn(t * 6.2) * bump(t, .52, .86); st_ = keys(t, [(0, 0), (.06, .35), (.12, 1), (.30, .85), (.65, .5), (1, 0)])
    lf = lambda c0, c1: bump(t, c0, c1)
    P = trunk(df=-.085 * st_, du=-.030 * st_ - .012 * bump(t, .28, .40) - .012 * bump(t, .46, .56), pitch=rad(4.2) * st_, ds=.018 * bump(t, .18, .60), roll=rad(-1.0) * bump(t, .16, .62), tos=(rad(6) * st_, 0, 0))
    neck(P, [rad(9) * j, rad(13) * j, rad(12) * j + rad(3) * sh * .3, rad(15) * j - rad(9) * bump(t, .55, .9)], [rad(2) * sh, rad(4) * sh, rad(8) * sh, rad(13) * sh], [0, 0, rad(4) * sh, rad(9) * sh], jaw=rad(7) * bump(t, .05, .30) + rad(4) * bump(t, .55, .8))
    e = keys(t, [(0, 0), (.07, 1), (.40, 1), (.55, -.6), (.85, -.3), (1, 0)]); ears(P, (rad(8) + rad(16) * e, rad(3) * (1 - abs(e))), (rad(8) + rad(16) * e, rad(3) * (1 - abs(e))))
    q = keys(t, [(0, 0), (.12, 1), (.45, .8), (.75, .3), (1, 0)]); tail(P, (rad(30) * q, rad(22) * q, rad(12) * q), (rad(16) * sn(t * 2.) * q, rad(24) * sn(t * 2. - .08) * q, rad(30) * sn(t * 2. - .16) * q))
    up = keys(t, [(0, 0), (.17, 0), (.27, 1), (.34, 0), (.38, 0), (.46, .85), (.525, 0), (1, 0)]); L = np.radians([8, -14, 49, -36, -44, -50]) * up
    stand(P, lift={'RF': L} if up > 1e-6 else None); return finish(P)
CLIPS = {   # nom: (kadrlar, funksiya, takrorlanadi, tezlik m/s)
 'turish': (180, idle, True, 0), 'yurish': (30, WALK, True, 1.70), 'yelish': (20, TROT, True, 3.80), 'chopish': (15, GALLOP, True, 10.0), 'hurkish': (51, spook, False, 0)}
if __name__ == '__main__':
    print('orqa oyoq uzunligi oralig\'i', _D[0].round(3), _D[-1].round(3))
    for nm, (N, fn, loop, v) in CLIPS.items():
        viol.clear(); low = {}; air = 0; jm = {}
        q0 = fn(0.); q1 = fn(1. - 1e-9)
        for i in range(N * 2 + 1):
            P = fn(min(i / N / 2, 1 - 1e-9)); on = 0
            for n in B:
                if B[n][3]: low[n] = min(low.get(n, 9), P.pos[n][2])
                if 'tuyoq' in n: z = P.tip(n)[2]; low['uch ' + n] = min(low.get('uch ' + n, 9), z); on += z < .004
            air += on == 0
        vm = {}; [vm.__setitem__(a, max(vm.get(a, 0), abs(b))) for a, b in viol]; e = max(np.abs(q0.R[n] - q1.R[n]).max() for n in B)
        print(nm, N, 'yetmaslik', {k: round(float(x), 3) for k, x in vm.items()}, 'halqa', round(float(e), 5), 'havoda %', round(100 * air / (2 * N + 1)), 'eng past', {k: round(float(x), 3) for k, x in low.items() if x < .05 and 'uch' in k})
