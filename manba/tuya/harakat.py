"""Tuya skeleti va harakatlari: sof hisob (numpy). f-u tekisligida teskari kinematika.
Suyak: nom -> (ota, bosh nuqta (f,s,u), uchi (f,s,u), deform)"""
import numpy as np
FPS = 30
B = {}
def _b(n, ota, a, b, d=True): B[n] = (ota, np.array(a, float), np.array(b, float), d)
_b('ildiz', None, (0, 0, 0), (0, 0, .3), False)
_b('tos', 'ildiz', (-.42, 0, 1.42), (-.08, 0, 1.44)); _b('kokrak', 'tos', (-.08, 0, 1.44), (.50, 0, 1.38))
_b('boyin1', 'kokrak', (.54, 0, 1.335), (.82, 0, 1.235)); _b('boyin2', 'boyin1', (.82, 0, 1.235), (1.06, 0, 1.345)); _b('boyin3', 'boyin2', (1.06, 0, 1.345), (1.19, 0, 1.63))
_b('boyin4', 'boyin3', (1.19, 0, 1.63), (1.262, 0, 1.915)); _b('bosh', 'boyin4', (1.262, 0, 1.915), (1.70, 0, 1.90)); _b('jag', 'bosh', (1.330, 0, 1.895), (1.70, 0, 1.775))
_b('dum1', 'tos', (-.80, 0, 1.44), (-.915, 0, 1.18)); _b('dum2', 'dum1', (-.915, 0, 1.18), (-.90, 0, .78))
for k, g in (('L', 1), ('R', -1)):
    _b('quloq_' + k, 'bosh', (1.250, g * .068, 2.045), (1.230, g * .12, 2.15))
    _b('yelka_' + k, 'kokrak', (.42, g * .17, 1.52), (.345, g * .205, 1.05)); _b('bilak_' + k, 'yelka_' + k, (.345, g * .205, 1.05), (.405, g * .172, .565))
    _b('oldkaft_' + k, 'bilak_' + k, (.405, g * .172, .565), (.410, g * .163, .145)); _b('oldtovon_' + k, 'oldkaft_' + k, (.410, g * .163, .145), (.578, g * .163, .0))
    _b('son_' + k, 'tos', (-.53, g * .15, 1.40), (-.385, g * .195, 1.06)); _b('boldir_' + k, 'son_' + k, (-.385, g * .195, 1.06), (-.680, g * .167, .64))
    _b('orqakaft_' + k, 'boldir_' + k, (-.680, g * .167, .64), (-.610, g * .16, .145)); _b('orqatovon_' + k, 'orqakaft_' + k, (-.610, g * .16, .145), (-.452, g * .16, .0))
# ushlagichlar (deform emas), o'qlari Godot dunyosi bilan bir xil
for n, o, p in (('orindiq', 'kokrak', (-.065, 0, 1.75)), ('egar', 'kokrak', (-.065, 0, 1.40)), ('boyinbog', 'boyin3', (1.155, 0, 1.55)), ('qongiroq', 'boyin3', (1.400, 0, 1.450)), ('yugan', 'bosh', (1.262, 0, 1.915)),
                ('arqon', 'bosh', (1.597, 0, 1.758)), ('arqon_orqa', 'tos', (-.62, 0, 1.62))): _b(n, o, p, np.array(p) + (0, 0, .08), False)
ORDER = list(B)
R_ = lambda th, v: np.array([v[0] * np.cos(th) - v[1] * np.sin(th), v[0] * np.sin(th) + v[1] * np.cos(th)])
ang = lambda v: np.arctan2(v[1], v[0])
fu = lambda n, i=1: B[n][i][[0, 2]]
rad = np.radians
def rot(pitch=0., yaw=0., roll=0.):
    """dunyo burilishi (f,s,u): pitch>0 tumshuq tepaga, yaw>0 chapga, roll>0 chap yon tepaga"""
    c, s = np.cos(pitch), np.sin(pitch); P = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
    c, s = np.cos(yaw), np.sin(yaw); Y = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    c, s = np.cos(roll), np.sin(roll); X = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    return Y @ X @ P
FA, FBv, FC = fu('yelka_L', 2) - fu('yelka_L'), fu('bilak_L', 2) - fu('bilak_L'), fu('oldkaft_L', 2) - fu('oldkaft_L')
HA, HBv, HC = fu('son_L', 2) - fu('son_L'), fu('boldir_L', 2) - fu('boldir_L'), fu('orqakaft_L', 2) - fu('orqakaft_L')
FT = fu('oldtovon_L') - fu('oldtovon_L', 2); HT = fu('orqatovon_L') - fu('orqatovon_L', 2)      # barmoq uchidan to'piqqacha
viol = []
def two(S, a, w, F, side, nm=''):
    d = F - S; D = np.linalg.norm(d); la, lw = np.linalg.norm(a), np.linalg.norm(w)
    if D > la + lw - 1e-4: viol.append((nm, D - la - lw)); D2 = la + lw - 1e-4
    elif D < abs(la - lw) + 1e-4: viol.append((nm, D - abs(la - lw))); D2 = abs(la - lw) + 1e-4
    else: D2 = D
    al = np.arccos(np.clip((la * la + D2 * D2 - lw * lw) / (2 * la * D2), -1, 1)); th = ang(d) + side * al
    E = S + la * np.array([np.cos(th), np.sin(th)]); return th - ang(a), ang(F - E) - ang(w), E
class Pose:
    """bitta kadr: har suyakning dunyodagi burilishi (3x3) va tos/kurak siljishi"""
    def __init__(s): s.R = {n: np.eye(3) for n in B}; s.t = {}; s.pos = {}
    def fk(s):
        for n in ORDER:
            o, a, _, _ = B[n]
            s.pos[n] = (a if o is None else s.pos[o] + s.R[o] @ (a - B[o][1])) + s.t.get(n, 0)
        return s.pos
    def tip(s, n): return s.pos[n] + s.R[n] @ (B[n][2] - B[n][1])
def body(P, df=0, ds=0, du=0, pitch=0, yaw=0, roll=0, bend=(0, 0, 0)):
    P0 = np.array([-.05, 0, 1.3]); R = rot(pitch, yaw, roll); h = B['tos'][1]
    P.t['tos'] = P0 + (df, ds, du) + R @ (h - P0) - h; P.R['tos'] = R; P.R['kokrak'] = R @ rot(*bend)
    for n in ('dum1', 'dum2', 'egar', 'orindiq', 'arqon_orqa'): P.R[n] = R
def neck(P, pit, yaw=(0,) * 5, roll=(0,) * 5):
    """pit/yaw: boyin1..4 va bosh uchun dunyo burchaklari (radian), tana burilishiga qo'shimcha emas"""
    for n, a, b, c in zip(('boyin1', 'boyin2', 'boyin3', 'boyin4', 'bosh'), pit, yaw, roll): P.R[n] = rot(a, b, c)
    for n in ('jag', 'quloq_L', 'quloq_R', 'yugan', 'arqon'): P.R[n] = P.R['bosh']
    P.R['qongiroq'] = P.R['boyinbog'] = P.R['boyin3']
def leg(P, k, old, toe=None, pitch=0., flex=0., glide=0., C=None, thc=None, foot=None, wide=0.):
    """old=True oldingi oyoq. Ikki usul: (toe, pitch, flex) barmoq uchi berilgan; yoki (C, thc, foot) tizza/to'piq nuqtasi berilgan"""
    g = 1 if k == 'L' else -1; n = [x + k for x in (('yelka_', 'bilak_', 'oldkaft_', 'oldtovon_') if old else ('son_', 'boldir_', 'orqakaft_', 'orqatovon_'))]
    a, b, c, T, side = (FA, FBv, FC, FT, -1) if old else (HA, HBv, HC, HT, 1)
    if glide: P.t[n[0]] = np.array([glide, 0, 0])
    lean = 0.
    P.fk(); S3 = P.pos[n[0]]; S = S3[[0, 2]]
    if C is None:
        toe = np.asarray(toe, float); F = toe[[0, 2]] + R_(pitch, T); w = b + R_(side * flex, c); ta, tb, E = two(S, a, w, F, side, n[0]); tc = tb + side * flex; tf = pitch; want = toe[1]
    else: ta, tb, E = two(S, a, b, np.asarray(C, float), side, n[0]); tc = thc; tf = foot; want = None
    for it in range(3):
        L = rot(0, 0, lean)
        for m, th in zip(n, (ta, tb, tc, tf)): P.R[m] = L @ rot(th)
        if want is None: P.R[n[3]] = rot(0, 0, lean) @ rot(tf); break
        P.R[n[3]] = rot(tf); P.fk(); e = want - P.tip(n[3])[1]; lean += e / max(S[1], .3)
    if C is not None and wide:
        for m, th in zip(n, (ta, tb, tc, tf)): P.R[m] = rot(0, 0, g * wide) @ rot(th)
    P.fk()
def smooth(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def bump(x, a, b): return np.sin(np.pi * np.clip((x - a) / (b - a), 0, 1)) ** 2
def keys(t, ks):
    from numpy import interp
    T = [k[0] for k in ks]; V = np.array([np.atleast_1d(k[1]) for k in ks], float)
    i = int(np.clip(np.searchsorted(T, t) - 1, 0, len(T) - 2)); x = smooth((t - T[i]) / (T[i + 1] - T[i])); r = V[i] + (V[i + 1] - V[i]) * x
    return r if len(r) > 1 else r[0]
# ---------- yurish ----------
def gait(ph, v, T, duty, lag, x_f, x_h, lift_f, lift_h, flex_f, flex_h, drop, bob, sway, roll, glide, npit, heel, trunk=0.):
    """ph 0..1. Chap orqa oyoq fazasi ph, chap oldingi ph-lag, o'ng tomon yarim davr keyin (iloqlab yurish)"""
    P = Pose(); tr = v * T * duty; w = 2 * np.pi
    c = ph - duty / 2 - lag / 2                       # c=0: chap tayanch o'rtasi
    body(P, df=.012 * np.cos(2 * w * c), ds=sway * np.cos(w * c), du=-drop + bob * np.cos(2 * w * c), pitch=trunk + rad(1.1) * np.sin(2 * w * (c - .05)), roll=roll * np.cos(w * (c - .04)), yaw=rad(1.6) * np.sin(w * c), bend=(rad(.8) * np.sin(2 * w * c), rad(-2.4) * np.sin(w * c), 0))
    q = 2 * w * (c + .10); s = np.sin(q); s1 = np.sin(q - .7); y = np.sin(w * c)
    neck(P, [npit * .9 * s, npit * 1.3 * s1, npit * .8 * s1, npit * .2 * s, npit * -.35 * s1 + rad(1.5)], [rad(-1.0) * y, rad(-.6) * y, rad(-.2) * y, 0, 0], [0, 0, 0, 0, rad(1.2) * np.cos(w * c)])
    P.R['jag'] = P.R['bosh'] @ rot(rad(.2) - rad(.8) * np.cos(q))
    for k, g in (('L', 1), ('R', -1)): P.R['quloq_' + k] = P.R['bosh'] @ rot(rad(-4) * np.sin(q), 0, 0)
    d = np.cos(w * (c - .12)); P.R['dum1'] = P.R['tos'] @ rot(rad(3) * s, 0, rad(-6) * d); P.R['dum2'] = P.R['tos'] @ rot(rad(6) * s, 0, rad(-14) * np.cos(w * (c - .22)))
    P.R['qongiroq'] = rot(rad(9) * np.sin(q - 1.2), 0, rad(11) * np.cos(w * (c - .15)))
    for k, off in (('L', 0.), ('R', .5)):
        g = 1 if k == 'L' else -1
        for old, o2, x0, lf, fl, tp in ((False, 0, x_h, lift_h, flex_h, HT), (True, lag, x_f, lift_f, flex_f, FT)):
            p = (ph - off - o2) % 1.0; lat = g * ((.163 if old else .16) - .028)
            if p < duty:
                x = p / duty; fx = x0 - tr * x; fz = 0.; hu = np.clip((x - .60) / .40, 0, 1); pt = -heel * hu ** 1.7 + rad(9) * (1 - smooth(x / .12)); fz = 0
                if x < .12: fz = 0; 
                kx = 0.035 * np.sin(np.pi * x) if old else (rad(5) - rad(17) * smooth((x - .45) / .55))
            else:
                x = (p - duty) / (1 - duty); Ts = T * (1 - duty); m0 = -v * Ts; h00 = 2 * x ** 3 - 3 * x ** 2 + 1; h10 = x ** 3 - 2 * x ** 2 + x; h01 = 1 - h00; h11 = x ** 3 - x ** 2
                fx = h00 * (x0 - tr) + h10 * m0 + h01 * x0 + h11 * m0; fz = lf * (np.sin(np.pi * x ** .80) ** 1.35)
                pt = -heel * (1 - smooth(x / .80)) * (1 + .9 * np.sin(np.pi * min(x / .55, 1))) + rad(6) * np.sin(np.pi * np.clip((x - .60) / .40, 0, 1))
                kx = fl * np.sin(np.pi * np.clip(x / .90, 0, 1) ** .85) ** 1.2 if old else rad(-12) + (rad(5) - rad(-12)) * smooth((x - .3) / .7) + fl * np.sin(np.pi * x ** .9) ** 1.2
            toe = np.array([fx, lat, fz])
            if fz == 0 and pt > 0: toe[2] = 0; tl = R_(pt, tp); toe[[0, 2]] = np.array([fx, 0]) + tp * [1, 1] - tl + np.array([0, .0]) if False else toe[[0, 2]]
            sc = np.sin(2 * np.pi * (p - .0)); mid = (fx - (x0 - tr / 2)) / tr
            leg(P, k, old, toe=toe, pitch=pt if fz > 0 or pt < 0 else 0., flex=kx, glide=(glide * np.clip(mid * 2.2, -1, 1) if old else 0))
    return P
WALK = dict(v=1.60, T=32 / 30, duty=.58, lag=.10, x_f=.578 + .42, x_h=-.452 + .40, lift_f=.115, lift_h=.085, flex_f=rad(58), flex_h=rad(24), drop=.055, bob=.012, sway=.034, roll=rad(2.0), glide=.075, npit=rad(3.6), heel=rad(40))
RUN = dict(v=5.0, T=18 / 30, duty=.38, lag=.05, x_f=.578 + .485, x_h=-.452 + .455, lift_f=.24, lift_h=.20, flex_f=rad(92), flex_h=rad(42), drop=.088, bob=-.026, sway=.030, roll=rad(2.6), glide=.085, npit=rad(4.5), heel=rad(52), trunk=rad(-1.0))
def stand_legs(P):
    for k, g in (('L', 1), ('R', -1)):
        leg(P, k, False, toe=(-.452, g * .16, 0), flex=rad(1)); leg(P, k, True, toe=(.578, g * .163, 0), flex=0)
def chew(P, t, n, amp=1.):
    """kavsh qaytarish: jag' pastga va yonga aylanib harakat qiladi; n - klipdagi marta soni"""
    a = 2 * np.pi * n * t; op = (1 - np.cos(a)) / 2
    P.R['jag'] = P.R['bosh'] @ rot(rad(-1.0) - rad(4.0) * op * amp, rad(4.5) * np.sin(a) * amp, 0)
def ears(P, t, fl):
    for k, g in (('L', 1), ('R', -1)):
        e = sum(bump(t, a, a + .05) * m + bump(t, a + .04, a + .09) * -.5 * m for a, m in fl[k]); P.R['quloq_' + k] = P.R['bosh'] @ rot(rad(-28) * e, g * rad(22) * e, g * rad(8) * e)
def tail(P, t, sw, amp=1., lay=0.):      # lay: yotganda dum uchi orqaga, yer ustiga yotadi
    a = 2 * np.pi * t; e = sum(bump(t, x, x + .22) * m for x, m in sw); e2 = sum(bump(t, x + .05, x + .27) * m for x, m in sw)
    P.R['dum1'] = P.R['tos'] @ rot(rad(-2) * abs(e), 0, rad(10) * np.sin(2 * a) * .25 + rad(20) * e * amp); P.R['dum2'] = P.R['tos'] @ rot(rad(-3) * abs(e2) - rad(48) * lay, 0, rad(12) * np.sin(2 * a - .8) * .3 + rad(38) * e2 * amp)
def idle(t):
    P = Pose(); a = 2 * np.pi * t
    body(P, ds=.012 * np.sin(a), du=-.012 + .004 * np.sin(2 * a), roll=rad(.7) * np.sin(a), pitch=rad(.25) * np.sin(2 * a), bend=(rad(.3) * np.sin(2 * a + 1), 0, 0))
    y = keys(t, [(0, 0), (.22, 0), (.34, 1), (.58, 1), (.72, 0), (1, 0)]); b = np.sin(2 * a); d = np.sin(a + .6)
    neck(P, [rad(.8) * b, rad(1.2) * b, rad(1.0) * d, rad(1.2) * d, rad(1.5) * d + rad(2.5) * y], [0, rad(3) * y, rad(8) * y, rad(15) * y, rad(24) * y], [0, 0, 0, rad(1) * d, rad(1.5) * d - rad(3) * y])
    chew(P, t, 6, 1 - .85 * bump(t, .30, .48)); ears(P, t, {'L': [(.10, 1.), (.36, .8)], 'R': [(.14, .8), (.62, 1.)]}); tail(P, t, [(.05, 1.), (.55, -1.)])
    P.R['qongiroq'] = rot(rad(2) * np.sin(2 * a), 0, rad(2) * np.sin(a)); stand_legs(P); return P
# ---------- cho'kish ----------
SF, SH = fu('yelka_L'), fu('son_L'); LV = SF - SH; LL = np.linalg.norm(LV)
FOOTF, FOOTH = fu('oldtovon_L'), fu('orqatovon_L')
def kneel(t, nk=0.):
    """t: 0 tik turgan, 1 yotgan"""
    P = Pose()
    hf = keys(t, [(0, 1.51), (.10, 1.49), (.40, .985), (.70, .955), (.93, .735), (1, .722)]); hh = keys(t, [(0, 1.39), (.12, 1.375), (.40, 1.33), (.73, .655), (.90, .60), (1, .60)])
    al = np.arcsin(np.clip((hf - hh) / LL, -1, 1)) - ang(LV); df = keys(t, [(0, 0), (.12, -.02), (.40, .06), (.72, .02), (1, .0)]); sw = .02 * bump(t, .08, .34) - .018 * bump(t, .30, .6)
    P0 = np.array([-.05, 1.3]); du = hf - (P0 + R_(al, SF - P0))[1]; body(P, df=df, ds=sw, du=du, pitch=al, roll=rad(2.2) * bump(t, .08, .34) - rad(1.5) * bump(t, .40, .75))
    for k, g, o in (('L', 1, 0.), ('R', -1, .045)):
        # old: tizza yerga tushadi, kaft orqaga buklanadi
        tt = np.clip((t - o) / (1 - .045) if t < 1 else 1, 0, 1); x = keys(tt, [(0, 0), (.10, 0), (.375, 1), (1, 1)])
        th = rad(keys(tt, [(0, 0), (.10, -3), (.24, -62), (.375, -97), (.70, -95), (.92, -94), (1, -94)]))
        C0 = FOOTF - R_(min(0, max(th, rad(-3))), FC); C1 = np.array([keys(tt, [(0, .63), (.4, .60), (.72, .62), (.93, .675), (1, .68)]), .078])
        C = C0 + (C1 - C0) * np.array([x, x]); C[0] += .07 * np.sin(np.pi * x)
        P.fk(); S = P.pos['yelka_' + k][[0, 2]]; d = C - S; Lm = np.linalg.norm(FA) + np.linalg.norm(FBv) - .002
        if np.linalg.norm(d) > Lm: C = S + d * Lm / np.linalg.norm(d) if x < .98 else np.array([S[0] + np.sqrt(max(Lm ** 2 - (S[1] - C[1]) ** 2, 0)), C[1]])
        fo = rad(keys(tt, [(0, 0), (.10, 3), (.24, -38), (.40, -45), (1, -56)]))
        if tt > .10:                                  # tovon yerga kirmasin: kaft kerakligicha ko'tariladi
            for _ in range(90):
                low = (C + R_(th, FC))[1] + min(R_(th + fo, np.array(q_))[1] for q_ in ((.175, -.145), (-.06, -.145), (.175, -.09)))
                if low > .0: break
                th -= rad(1)
        leg(P, k, True, C=C, thc=th, foot=th + fo, wide=rad(keys(t, [(0, 0), (.6, 0), (1, 2.0)])))
        if tt < .10: P.R['oldtovon_' + k] = np.eye(3)
        # orqa: oyoq oldinga bir qadam surilib, keyin to'piq orqaga yotadi
        s0 = (.16, .30) if k == 'L' else (.27, .41); sx = smooth((t - s0[0]) / (s0[1] - s0[0])); F = np.array([FOOTH[0] + .20 * sx, FOOTH[1] + .06 * bump(t, *s0)])
        z = smooth((t - .40) / .36); F = F + (np.array([-.300, .143]) - F) * z
        q = rad(keys(t, [(0, 0), (.14, 1), (.40, 4), (.60, 48), (.74, 82), (1, 87)])); ft = rad(keys(t, [(0, 0), (.42, 0), (.74, 2), (1, 2)]))
        leg(P, k, False, C=F - R_(q, HC), thc=q, foot=ft, wide=rad(keys(t, [(0, 0), (.4, 0), (1, 4.0)])))
    return P, al
def kneel_neck(P, al, off, yaw=0.):
    neck(P, [al * .75 + off[0], al * .45 + off[1], al * .2 + off[2], off[3], off[4]], [0, yaw * .2, yaw * .5, yaw * .8, yaw]); P.R['jag'] = P.R['bosh']; P.R['qongiroq'] = np.eye(3)
LIE = (rad(9), rad(6), rad(2), rad(0), rad(2))
def chok(t):
    P, al = kneel(t); o = [keys(t, [(0, 0), (.10, a), (.34, b), (.62, c), (.85, d), (1, e)]) for a, b, c, d, e in zip((rad(-7), rad(-9), rad(-9), rad(-6), rad(-12)), (rad(10), rad(13), rad(5), 0, rad(4)), (rad(0), rad(-3), rad(-6), rad(-4), rad(-4)), (rad(12), rad(10), rad(5), rad(1), rad(4)), LIE)]
    kneel_neck(P, al, o); tail(P, t, [(.15, .8), (.6, -.6)], 1., smooth((t - .45) / .35)); ears(P, t, {'L': [(.3, .8)], 'R': [(.33, .8)]}); return P
def turush(t):
    x = keys(t, [(0, 1), (.08, 1), (.24, .86), (.30, .76), (.55, .40), (.62, .385), (.93, 0), (1, 0)]); P, al = kneel(x)
    o = [keys(t, [(0, e), (.13, a), (.40, b), (.62, c), (.85, d), (1, 0)]) for a, b, c, d, e in zip((rad(13), rad(12), rad(5), rad(2), rad(6)), (rad(-6), rad(-10), rad(-12), rad(-8), rad(-8)), (rad(4), rad(6), rad(0), rad(-2), rad(0)), (rad(6), rad(6), rad(3), 0, rad(3)), LIE)]
    kneel_neck(P, al, o); tail(P, t, [(.2, 1.), (.7, -.8)], 1., smooth((x - .45) / .35)); ears(P, t, {'L': [(.1, .8)], 'R': [(.5, .8)]}); return P
def lie(t):
    P, al = kneel(1.); a = 2 * np.pi * t; b = np.sin(2 * a); d = np.sin(a + .5); y = keys(t, [(0, 0), (.40, 0), (.52, -1), (.74, -1), (.88, 0), (1, 0)])
    neck(P, [al * .75 + LIE[0] + rad(.8) * b, al * .45 + LIE[1] + rad(1.0) * b, al * .2 + LIE[2] + rad(1.) * d, LIE[3] + rad(1.) * d, LIE[4] + rad(1.4) * d + rad(3) * y * -1], [0, rad(4) * y, rad(10) * y, rad(18) * y, rad(27) * y])
    chew(P, t, 6, 1 - .85 * bump(t, .46, .62)); ears(P, t, {'L': [(.22, 1.), (.70, .7)], 'R': [(.05, .8), (.50, 1.)]}); tail(P, t, [(.3, .5)], .6, 1.); return P
CLIPS = {   # nom: (kadrlar, funksiya, takrorlanadi, tezlik m/s)
 'turish': (150, idle, True, 0), 'yurish': (32, lambda t: gait(t, **WALK), True, WALK['v']), 'yelish': (18, lambda t: gait(t, **RUN), True, RUN['v']),
 'chok': (105, chok, False, 0), 'yotish': (150, lie, True, 0), 'turush': (100, turush, False, 0)}
if __name__ == '__main__':
    for nm, (N, fn, loop, v) in CLIPS.items():
        viol.clear(); prev = None; slip = 0; low = {}; q0 = None
        for i in range(N + 1):
            P = fn(i / N); P.fk(); tips = {n: P.tip(n) for n in B if 'tovon' in n}
            for n in B:
                if B[n][3]: low[n] = min(low.get(n, 9), P.pos[n][2])
            if prev and v:
                for n in tips:
                    if tips[n][2] < .002 and prev[n][2] < .002: slip = max(slip, abs((tips[n][0] - prev[n][0]) * FPS + v), abs(tips[n][1] - prev[n][1]) * FPS)
            prev = tips; q0 = q0 or (P if i == 0 else None)
        e = max(np.abs(P.R[n] - q0.R[n]).max() for n in B) if loop else 0
        vm = {}; [vm.__setitem__(a, max(vm.get(a, 0), abs(b))) for a, b in viol]
        print(nm, N, 'yetmaslik', {k: round(x, 3) for k, x in vm.items()}, 'sirpanish m/s', round(slip, 3), 'halqa', round(e, 5), 'eng past', {k: round(x, 3) for k, x in low.items() if x < .11})
