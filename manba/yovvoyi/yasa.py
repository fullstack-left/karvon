"""Karvon: jayron va tulki. SDF -> yengil to'r -> JSON (Godot'da tools/yovvoyi.gd .res qiladi).
O'qlar: f oldinga, s yonga, u tepaga, metr. python3 yasa.py chiqish_papka
Har uchida: rang; oyoq raqami (0 tana, 1-4) va og'irligi; bosh-bo'yin og'irligi (o'tlaganda egiladi); dum."""
import json, os, sys
import numpy as np
from skimage.measure import marching_cubes
import fast_simplification
from sdf import Shape, ell, tube, loft_f, noise
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
mix = lambda a, b, t: a*(1-t[:, None])+np.asarray(b)*t[:, None]
def rgb(h): return np.array([int(h[i:i+2], 16)/255 for i in (1, 3, 5)])

def jayron():
    S = Shape(); T = lambda p, k, n=12: S.add(*tube(p, n=n), k=k)
    S.add(*loft_f([(-.40, .56, .68, .035), (-.33, .49, .725, .085), (-.20, .455, .735, .112), (-.05, .435, .715, .118), (.10, .425, .705, .112), (.22, .435, .715, .098), (.31, .475, .70, .072), (.365, .53, .66, .03)], ex=2.0, low=-.08))
    S.add(*ell((-.27, .05, .61), (.115, .065, .125), .2), k=.05); S.add(*ell((.23, .055, .57), (.085, .05, .13), -.3), k=.05)
    T([(.26, 0, .62, .085, .062), (.335, 0, .73, .062, .044), (.395, 0, .85, .050, .036), (.44, 0, .945, .047, .036)], .05, 20)
    T([(.425, 0, .965, .055, .043), (.49, 0, .945, .050, .040), (.56, 0, .905, .034, .028), (.615, 0, .873, .026, .022), (.635, 0, .862, .018, .016)], .025, 16)
    FO = [(.235, .062, .56, .055, .035), (.225, .066, .44, .031, .024), (.235, .066, .33, .0185, .0165), (.236, .066, .30, .020, .018), (.232, .066, .17, .0115, .0105), (.232, .066, .085, .0135, .012), (.243, .066, .04, .0125, .012), (.255, .066, .008, .016, .014)]
    HI = [(-.275, .062, .60, .085, .045), (-.255, .072, .47, .056, .034), (-.315, .070, .365, .030, .022), (-.372, .068, .30, .021, .017), (-.360, .068, .20, .0125, .011), (-.350, .068, .09, .0140, .012), (-.338, .068, .04, .0125, .012), (-.324, .068, .008, .016, .014)]
    T(FO, .02, 40); T(HI, .025, 40)
    T([(.445, .028, .985, .017, .015), (.428, .040, 1.06, .015, .014), (.392, .060, 1.14, .0125, .012), (.372, .070, 1.205, .010, .010), (.385, .058, 1.26, .005, .005)], .006, 18)   # shox
    T([(.425, .038, .985, .018, .010), (.395, .080, 1.03, .024, .010), (.372, .118, 1.065, .006, .005)], .008, 10)   # quloq
    T([(-.385, 0, .665, .022, .018), (-.425, 0, .60, .020, .015), (-.435, 0, .515, .010, .008)], .012, 10)
    def rang(p):
        f, s, u = p.T; n = noise(p, 26, 1)*.018
        c = np.tile(rgb('#DDB98A'), (len(p), 1)); c = mix(c, rgb('#C2945F'), sm(.64, .74, u)*(f < .30))
        oq = 1-sm(.485, .525, u+n+.06*sm(.1, .3, f)); c = mix(c, rgb('#F2E9DA'), oq*(u > .40)*(f < .36))
        c = mix(c, rgb('#A0703F'), np.exp(-((u-.54-n)/.016)**2)*(np.abs(f) < .3)*(np.abs(s) > .06)*.75)
        c = mix(c, rgb('#F2E9DA'), sm(-.375, -.395, f)*0+(1-sm(-.40, -.365, f))*(np.abs(s) < .06)*(u > .45)*(u < .66))
        c = mix(c, rgb('#E3C9A3'), (1-sm(.30, .46, u))*(u < .46))                     # oyoq
        bosh = (f > .40)*(u > .80); c = mix(c, rgb('#EADBC4'), bosh*sm(.50, .60, f)*.9)
        c = mix(c, rgb('#7C5533'), bosh*np.exp(-((u-(.945-(f-.49)*.62))/.012)**2)*(f > .49)*.8)
        c = mix(c, rgb('#F2E9DA'), (f > .26)*(f < .56)*(u < .88-(.44-f)*.9)*(np.abs(s) < .02)*(u > .60)*1.0)
        c = mix(c, rgb('#2A1D16'), (u > .992)*(np.abs(s) < .085)*(f < .47)*1.0)          # shox
        c = mix(c, rgb('#1E1512'), (f > .626)*1.0); c = mix(c, rgb('#140E0C'), (np.hypot(f-.497, u-.955) < .0135)*(np.abs(s) > .030)*1.0)
        c = mix(c, rgb('#241912'), (f < -.392)*(u < .64)*(np.abs(s) < .03)*1.0); c = mix(c, rgb('#2A2019'), (u < .028)*1.0)
        return c
    return S, rang, dict(bel=[.235, -.275], son=[.50, .52], tizza=[.315, .30], oyoq=(FO, HI), bosh=(.26, .62, .42), dum=-.39), ((-.47, .67), .15, 1.30), .0075, 1500

def tulki():
    S = Shape(); T = lambda p, k, n=12: S.add(*tube(p, n=n), k=k)
    S.add(*loft_f([(-.27, .27, .345, .03), (-.21, .225, .385, .062), (-.10, .222, .39, .068), (.02, .205, .385, .072), (.12, .195, .385, .070), (.19, .215, .375, .052), (.23, .26, .34, .02)], ex=2.0))
    S.add(*ell((-.18, .035, .30), (.075, .04, .075), .2), k=.035); S.add(*ell((.13, .038, .29), (.055, .032, .08), -.2), k=.035)
    T([(.15, 0, .325, .068, .056), (.215, 0, .385, .058, .050), (.255, 0, .43, .050, .046)], .035, 14)
    T([(.245, 0, .445, .050, .052), (.29, 0, .44, .044, .042), (.335, 0, .415, .024, .021), (.385, 0, .397, .016, .013), (.40, 0, .392, .009, .008)], .02, 16)
    FO = [(.135, .036, .29, .036, .024), (.128, .038, .20, .021, .017), (.134, .038, .13, .0135, .012), (.131, .038, .06, .0105, .0095), (.140, .038, .018, .013, .012), (.160, .038, .008, .010, .012)]
    HI = [(-.17, .036, .30, .052, .030), (-.155, .042, .215, .034, .022), (-.195, .041, .15, .017, .014), (-.225, .040, .115, .0135, .011), (-.217, .040, .05, .0105, .0095), (-.205, .040, .018, .013, .012), (-.185, .040, .008, .010, .012)]
    T(FO, .015, 30); T(HI, .018, 30)
    T([(.250, .028, .475, .024, .014), (.243, .040, .52, .017, .010), (.240, .047, .555, .004, .004)], .008, 10)
    T([(-.255, 0, .335, .024, .022), (-.33, 0, .325, .036, .034), (-.44, 0, .285, .050, .046), (-.55, 0, .245, .046, .042), (-.63, 0, .225, .012, .012)], .02, 20)
    def rang(p):
        f, s, u = p.T; n = noise(p, 34, 2)*.012
        c = np.tile(rgb('#D28D4C'), (len(p), 1)); c = mix(c, rgb('#B06C36'), sm(.345, .395, u+n)*(f < .2)*(f > -.27)*.8)
        c = mix(c, rgb('#EFE3D0'), (1-sm(.235, .262, u+n))*(u > .19)*(f > -.24)); c = mix(c, rgb('#EFE3D0'), (f > .15)*(f < .27)*(u < .395-(.27-f)*.4)*(u > .24)*1.0)
        c = mix(c, rgb('#F3EADC'), (f > .275)*(u < .425-(f-.29)*.22)*1.0); c = mix(c, rgb('#2B1D17'), (u < .135)*(f > -.25)*sm(.15, .11, u)*0+(1-sm(.10, .15, u))*(f > -.25))
        c = mix(c, rgb('#2B1D17'), (u > .515)*1.0); c = mix(c, rgb('#17100D'), (f > .392)*1.0); c = mix(c, rgb('#17100D'), (np.hypot(f-.315, u-.452) < .0095)*(np.abs(s) > .018)*1.0)
        c = mix(c, rgb('#F3EADC'), (f < -.565-n)*1.0); return c
    return S, rang, dict(bel=[.13, -.165], son=[.25, .26], tizza=[.125, .12], oyoq=(FO, HI), bosh=(.15, .32, .24), dum=-.26), ((-.68, .44), .11, .59), .0055, 1300

for name, fn in (('jayron', jayron), ('tulki', tulki)):
    S, rang, sk, ((f0, f1), sw, u1), h, tri = fn()
    F, Y, U = np.arange(f0, f1, h, np.float32), np.arange(-sw, sw, h*.8, np.float32), np.arange(-.02, u1, h, np.float32)
    g = np.stack(np.meshgrid(F, Y, U, indexing='ij'), -1).reshape(-1, 3); g[:, 1] = np.abs(g[:, 1])
    D = np.concatenate([S(q) for q in np.array_split(g, 40)]).reshape(len(F), len(Y), len(U))
    v, t, _, _ = marching_cubes(D, 0.0); v = np.stack([f0+v[:, 0]*h, -sw+v[:, 1]*h*.8, -.02+v[:, 2]*h], 1).astype(np.float32)
    v, t = fast_simplification.simplify(v, t.astype(np.int32), target_count=tri, agg=5)
    e = 1e-3; q = v.copy(); q[:, 1] = np.abs(q[:, 1]); G = np.stack([S(q+d)-S(q-d) for d in (np.array([e, 0, 0], np.float32), np.array([0, e, 0], np.float32), np.array([0, 0, e], np.float32))], 1)
    G[:, 1] *= np.where(v[:, 1] < 0, -1, 1); G /= np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-6)
    c = np.clip(rang(q), 0, 1); ko = np.clip(.80+.20*(G[:, 2]*.5+.5), 0, 1); c = c*ko[:, None]
    leg = np.zeros(len(v)); w = np.zeros(len(v))
    for i, line in enumerate(sk['oyoq']):
        P = np.array(line)[:, [0, 2]]; near = np.interp(v[:, 2], P[::-1, 1], P[::-1, 0]); rad = np.interp(v[:, 2], P[::-1, 1], np.array(line)[::-1, 3])
        m = (np.abs(v[:, 0]-near) < rad*1.5+.012)*(v[:, 2] < sk['son'][i])*(np.abs(v[:, 1]) > .004)
        ww = m*sm(0, 1, (sk['son'][i]-v[:, 2])/(sk['son'][i]*.30)); a = ww > w; leg[a] = 1+i*2+(v[a, 1] > 0); w[a] = ww[a]
    f2, u2, _ = sk['bosh']; b = sm(0, .16 if name == 'jayron' else .09, (v[:, 0]-f2)*.55+(v[:, 2]-u2)*.85)*(v[:, 0] > f2-.05); b[(w > 0)] = 0
    d = np.clip((sk['dum']-v[:, 0])/.2, 0, 1)
    # Godot: -z oldinga, x o'ngga (s chapga musbat edi)
    pos = np.stack([-v[:, 1], v[:, 2], -v[:, 0]], 1); nor = np.stack([-G[:, 1], G[:, 2], -G[:, 0]], 1)
    fn_ = np.cross(pos[t[:, 1]]-pos[t[:, 0]], pos[t[:, 2]]-pos[t[:, 0]]); flip = (fn_*nor[t[:, 0]]).sum(1) > 0; t[flip] = t[flip][:, ::-1]   # Godot: soat mili bo'yicha
    json.dump(dict(pos=pos.round(4).ravel().tolist(), nor=nor.round(3).ravel().tolist(), rang=c.round(3).ravel().tolist(), oyoq=np.stack([leg, w], 1).round(3).ravel().tolist(), egil=np.stack([b, d], 1).round(3).ravel().tolist(), tri=t.ravel().tolist(),
        son=sk['son'], bel=sk['bel'], tizza=sk['tizza'], bosh=list(sk['bosh'])), open(f'{OUT}/{name}.json', 'w'))
    print(name, len(v), 'uch', len(t), 'uchburchak')
