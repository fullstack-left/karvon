# Amal belgilari
from umumiy import *
import naqsh as Q
import tirik as Ti
from mollar import qop_m, arqon_m, BOZ, BOZ2
S = '/home/claude/sanat'


def metall(rang, ikki, rough=.25, **k):
    d = dict(metal=1, var=.25, scale=6, ao=.6, aod=.08, qirra=.6); d.update(k); return mat(rang, ikki, rough, **d)


def yogoch(a='#8a5128', b='#4e2810', cho=(1.5, 12, 12), **k):
    d = dict(ao=.6, aod=.08, qirra=.5, coat=.3); d.update(k); return mat(a, b, .45, cho=cho, **d)


def tanga_o(m, r=.3, h=.045):
    o = aylanma([(0, 0), (r * .93, 0), (r * .985, h * .15), (r, h * .5), (r * .985, h * .9), (r * .955, h * 1.0), (r * .90, h * .98), (r * .87, h * .88), (0, h * .88)], m, 96, 60,
                sh=lambda a, t, x, z: (x * (1 + .014 * sin(a * 3 + r * 9) + .010 * sin(a * 7 + 1)), z)); uv = o.data.uv_layers[0].data
    for l in o.data.loops: c = o.data.vertices[l.vertex_index].co; uv[l.index].uv = (.5 + c.x / r * .5, .5 + c.y / r * .5)
    return o


def kumush(seed=0, rang=None):
    g = Q.tanga(seed=seed)
    if rang: g = g * np.array(rang, np.float32)
    return mat(img=rasm(g), rough=.30, metal=1, var=.12, scale=5, ao=.5, aod=.05, chuq=.012, bump=.08, bscale=20)


def tanga():
    yangi(az=-14, el=38); k, k2 = kumush(0), kumush(1); r = .42; h = .07
    for loc, rot, m in (((-.36, .10, 0), (0, 0, .4), k2), ((.40, .20, 0), (0, 0, 1.2), k), ((.05, -.36, .055), (.13, -.03, .1), k)):
        o = tanga_o(m, r, h); o.location = loc; o.rotation_euler = rot
    o = tanga_o(k, r, h); o.location = (.05, .16, .46); o.rotation_euler = (math.radians(66), math.radians(10), .16); chiz('tanga')


def savdo():
    yangi(az=-10, el=11); jz = metall('#f6c25c', '#c98a30', .3, ao=.45)
    aylanma([(0, 0), (.27, 0), (.285, .03), (.26, .065), (.17, .085), (.085, .13), (.05, .20), (.045, .30), (.07, .34), (.045, .38), (.036, .62), (.034, .92), (.055, .96), (.075, 1.0), (.05, 1.045), (.028, 1.075), (.05, 1.115), (.045, 1.16), (0, 1.20)], jz, 48, 110)
    q = .11; c = Vector((0, -.05, 1.0)); U = lambda x: c + Vector((x * cos(q), 0, -x * sin(q)))
    def shay(u, v): x = (v - .5) * 1.36; r = .046 * (1 - .4 * abs(v - .5) * 2) + .012 * math.exp(-((abs(x) - .3) / .03) ** 2); p = U(x); p.z += .05 * (1 - (2 * abs(v - .5)) ** 2) - .02; return p + Vector((0, r * cos(u * 2 * pi), r * 1.35 * sin(u * 2 * pi)))
    tor(shay, 16, 70, jz, True)
    tanga_kichik = tanga_o(mat(img=rasm(Q.tanga() * np.array([1., .80, .42], np.float32)), rough=.35, metal=1, var=.1, ao=.4, aod=.04, chuq=.006), .125, .034); tanga_kichik.hide_render = True
    rn = random.Random(4)
    for sx in (-1, 1):
        u = U(sx * .66); pz = u.z - .60; shar(.035, u, m=jz)
        o = aylanma([(0, -.075), (.12, -.066), (.22, -.03), (.285, .025), (.30, .032), (.30, .042), (.28, .036), (.21, -.012), (.11, -.045), (0, -.053)], jz, 64, 50); o.location = (u.x, u.y, pz); o.scale = (1.18,) * 3
        for i in range(3):
            a = i * 2 * pi / 3 + .5; arqon([u, (u.x + .336 * cos(a), u.y + .336 * sin(a), pz + .042)], .02, jz, 2)
        if sx < 0:  # chapda: ipak to'pi va ziravor
            shar(1, (u.x, u.y, pz - .01), (.25, .25, .20), m=mat('#c8231a', '#8a0d08', .8, var=.2, scale=10, bump=.6, bscale=40, ao=.5, aod=.08), seg=40, sh=lambda p: p * (1 + .05 * noise.noise(p * 3)))
        else:
            for i in range(20):
                a, d = rn.uniform(0, 6.28), sqrt(rn.random()) * .18; nusxa(tanga_kichik, (u.x + d * cos(a), u.y + d * sin(a), pz - .035 + i * .0125), (rn.uniform(-.3, .3), rn.uniform(-.3, .3), a))
    for x, y, n in ((-.27, -.36, 3), (.30, -.36, 5), (.06, -.44, 1)):
        for i in range(n): nusxa(tanga_kichik, (x + rn.uniform(-.012, .012), y + rn.uniform(-.012, .012), i * .037), (0, 0, rn.uniform(0, 6)), 1.15)
    chiz('savdo')


def tekis(yo, ich=None, chuq=.1, m=None, y=0., bev=.006):
    """XZ tekisligidagi shakl (ichida teshigi bo'lishi mumkin), Y bo'ylab qalinlik."""
    cu = bpy.data.curves.new('t', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = chuq / 2; cu.bevel_depth = bev; cu.bevel_resolution = 1
    for P in [yo] + (ich or []):
        sp = cu.splines.new('POLY'); sp.points.add(len(P) - 1); sp.use_cyclic_u = True
        for i, (x, z) in enumerate(P): sp.points[i].co = (x, z, 0, 1)
    o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); o.rotation_euler.x = pi / 2; o.location.y = y
    if m: cu.materials.append(m)
    return o


def ravoq(w, z0, z1, z2, n=14):
    """O'tkir uchli ravoq konturi: yarim eni w, tubi z0, yelkasi z1, uchi z2."""
    P = [(-w, z0), (w, z0)]
    for i in range(n + 1): t = i / n; P.append((w * cos(t * pi / 2) ** .78, z1 + (z2 - z1) * sin(t * pi / 2) ** 1.12))
    return P + [(-x, z) for x, z in reversed(P[2:-1])]


def saroy():
    yangi(az=-26, el=13); g_ = lambda a, b: mat(a, b, .9, var=.3, scale=5, ao=.75, aod=.16, qirra=.5, bump=.5, bscale=38)
    gi = g_('#dcae72', '#b98549'); gi2 = g_('#cf9c5e', '#a57239'); q = lambda x0, z0, x1, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    ko = mat(img=rasm(Q.koshin()), proj='Object', rough=.2, var=.12, scale=6, ao=.5, aod=.08, coat=.7)  # naqsh Object koordinatada takrorlanadi
    tekis(q(-.47, 0, .47, 1.22), [ravoq(.265, .001, .50, .90)], .36, gi, -.10, .012)
    tekis(q(-.425, .02, .425, 1.17), [q(-.325, .021, .325, 1.0)], .02, ko, -.30); tekis(q(-.445, .0, .445, 1.19), [q(-.425, .001, .425, 1.17)], .03, gi2, -.30); tekis(q(-.325, .0, .325, 1.0), [q(-.305, .001, .305, .98)], .035, gi2, -.30)
    tekis([(-.305, .52)] + ravoq(.262, .52, .53, .905)[:1:-1] + [(.305, .52), (.305, .98), (-.305, .98)], None, .012, mat('#1c77a8', '#1d4f9c', .2, var=.2, scale=9, ao=.5, aod=.06, coat=.7), -.295)
    tekis(q(-.50, 1.21, .50, 1.27), None, .42, gi2, -.10, .012)
    for i in range(7): x = -.42 + i * .14; o = tekis(ravoq(.05, 1.26, 1.32, 1.385, 6), None, .07, gi, -.24, .008); o.location.x = x
    # eshik
    ta = yogoch('#8a4c22', '#4f270e', (14, 14, 1.5)); tekis(ravoq(.27, 0, .48, .86), None, .03, ta, .03); je = metall('#e2ab48', '#a56a1c', .3); qo = mat('#2a1408', ao=0, var=0)
    tekis(q(-.006, .0, .006, .84), None, .01, qo, .008, 0)
    for sx in (-1, 1):
        for z in (.12, .30, .48): tekis(q(min(sx * .03, sx * .23), z, max(sx * .03, sx * .23), z + .022), None, .012, je, .005, .003)
        arqon([(sx * .045 + .026 * cos(k), -.012, .37 + .026 * sin(k)) for k in [i / 10 * 2 * pi for i in range(10)]], .008, je, 1, yopiq=True)
        # yon devor, kungura, burj
        tekis(q(min(sx * .45, sx * .80), 0, max(sx * .45, sx * .80), .74), None, .22, gi2, .02, .012); tekis(ravoq(.095, .12, .38, .52, 8), None, .02, mat('#7a4c25', '#5d3516', .9, ao=.6), -.092).location.x = sx * .60
        for i in range(3): tekis(ravoq(.045, .73, .79, .845, 6), None, .07, gi, -.05, .008).location.x = sx * (.53 + i * .115)
        aylanma([(.185, 0), (.175, .1), (.155, .60), (.15, .86), (.175, .885), (.178, .93), (.15, .95), (.15, .97), (.0, .97)], gi, 48, 60).location = (sx * .90, -.04, 0)
        aylanma([(.1585, .66), (.162, .665), (.160, .77), (.156, .775)], ko, 48, 10, uvk=(1.2, .2)).location = (sx * .90, -.04, 0)
        aylanma([(.135, .96), (.14, .99), (.155, 1.05), (.13, 1.14), (.06, 1.21), (.012, 1.25), (.012, 1.30), (0, 1.31)], mat('#1fa0b0', '#1b6fa6', .2, var=.2, scale=10, ao=.4, coat=.8, qirra=.4), 40, 50, sh=lambda a, t, r, z: (r * (1 + .035 * abs(cos(a * 8)) * (z > .99) * (z < 1.24)), z)).location = (sx * .90, -.04, 0)
    tekis(q(-.36, 0, .36, .03), None, .30, gi2, -.38, .008); chiz('saroy')


def kundalik():
    yangi(az=-24, el=44); m = mat(img=rasm(Q.muqova()), rough=.42, var=.25, scale=5, ao=.6, aod=.12, coat=.25, bump=.35, bscale=40, chuq=.006); ch = mat('#6b2e12', '#3d1606', .5, var=.3, scale=6, ao=.6, aod=.1, qirra=.7, bump=.4, bscale=40, coat=.2)
    W, H_ = .46, .647; z = .02
    quti((W, H_, .022), ch, .12, 5, loc=(0, 0, .022)); q = mat('#eedcae', '#c9ac72', .8, var=.2, scale=2, ao=.6, aod=.06); g = q.node_tree  # varaqlar
    for i in range(15):
        d = random.uniform(-.008, .008); quti((W * .94 + d, H_ * .955 + d, .0066), q, .02, 3, loc=(.012 + d, d, .050 + i * .0125))
    zt = .25
    o = tor(lambda u, v: Vector(((u - .5) * 2 * W, (v - .5) * 2 * H_, .010 * sin(u * pi) * sin(v * pi))), 40, 50, m, qalin=.035, uvk=(1, 1)); o.location = (0, 0, zt + .03)
    # muqova yuzasining UV'si: 0..1
    tor(lambda u, v: Vector((-W - .055 * sin(u * pi) - .0, (v - .5) * 2 * H_, .02 + (zt - .0) * u)), 16, 30, ch, qalin=.03)
    for yv in (-.38, -.13, .13, .38): tor(lambda u, v: Vector((-W - .078 * sin(u * pi) ** .8 - .004, yv + (v - .5) * .05, .015 + (zt + .02) * u)), 16, 6, ch, qalin=.02)
    ip = mat('#c9a15a', '#7c5420', .7, ao=.6, aod=.05); arqon([(W + .03, -.05, .0), (W + .035, -.04, .15), (W + .02, -.03, .29), (W - .06, -.02, .30), (W - .09, .05, .305), (W - .05, .10, .30), (W + .03, .06, .27), (W + .08, -.02, .10), (W + .12, -.14, .02), (W + .16, -.30, .02)], .016, ip)
    # qamish qalam
    a, b = Vector((-.34, -.50, .315)), Vector((.40, .56, .40)); d = (b - a).normalized(); qa = yogoch('#d9a656', '#94591f', (6, 6, 1)); L = (b - a).length
    def ql(u, v):
        t = v * L; r = .036; k = max(0, 1 - t / .20); an = u * 2 * pi; r2 = r * (1 - .62 * k ** 1.3); r2 += .006 * math.exp(-((t - L * .62) / .012) ** 2); return Vector((r2 * cos(an) * (1 - .3 * k), r2 * sin(an) - .014 * k, t))
    o = tor(ql, 24, 90, qa, True); o.location = a; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    si = mat('#141018', rough=.15, var=0, ao=0, coat=.6); o = tor(lambda u, v: ql(u, v * .075) * 1 + Vector((cos(u * 2 * pi), sin(u * 2 * pi), 0)) * .0025, 24, 12, si, True); o.location = a; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    chiz('kundalik')


def xarita():
    yangi(az=-12, el=50); m = mat(img=rasm(Q.xarita()), rough=.8, var=.12, scale=3, ao=.6, aod=.18, sheen=.2, bump=.25, bscale=18); W, H_ = 1.42, 1.0; N = 220; r = .085; yo = []
    tek = W - .10; ds = .0
    for i in range(N + 1):   # kesim: chapda o'ram, tekis, o'ngda o'ram
        s = (i / N - .5) * (W + .95); x0 = W / 2 - .06
        if abs(s) < x0: yo.append((s, .035 + .035 * cos(s * 4.4)))
        else:
            k = (abs(s) - x0); a = k / r; rr = r * (1 - .028 * a); sg = 1 if s > 0 else -1; yo.append((sg * (x0 + rr * sin(a)), .035 + .035 * cos(x0 * 4.4) + r - rr * cos(a)))
    def f(u, v):
        x, z = yo[round(u * N)]; e = .010 * noise.noise(Vector((u * 22, v > .5, 0))) + .006 * noise.noise(Vector((u * 60, v > .5, 3))); k = abs(v - .5) * 2
        return Vector((x * (1 + .035 * (v - .5)), (v - .5) * H_ + e * k ** 6 * 2, z + .02 * sin(v * 5 + 1) * (abs(x) < W / 2 - .06)))
    o = tor(f, N, 50, m, qalin=.008); uv = o.data.uv_layers[0].data
    for l in uv: l.uv = ((l.uv[0] - .5) * (W + .95) / (W + .06) + .5, l.uv[1])
    # tosh va kompas o'rniga: bir burchagida hanjarcha emas, jez tosh bosqi
    chiz('xarita')


def yol():
    yangi(az=0, el=0, soya=False, uzoq=40, vt='Standard')
    g = Tugun('osmon'); g.n('OutputMaterial', Surface=g.n('Emission', Color=g.n('TexImage', {'image': rasm(Q.osmon())}).outputs[0], Strength=1.).outputs[0])
    n = 128; V = [(cos(i / n * 2 * pi), .6, sin(i / n * 2 * pi)) for i in range(n)]; obyekt(V, [tuple(range(n))][:], g.m, [((v[0] + 1) / 2, (v[2] + 1) / 2) for v in V])
    def tepa(fn, y, m):
        P = []; k = 90
        for i in range(k + 1): x = -1 + 2 * i / k; c = sqrt(max(0, 1 - x * x)); P.append((x, -c, min(c, max(-c, fn(x)))))
        V = []; F = []
        for x, a, b in P:
            for j in range(9): V.append((x, y - .05 * j / 8, a + (b - a) * (1 - j / 8)))
        for i in range(k):
            for j in range(8): q = i * 9 + j; F.append((q, q + 1, q + 10, q + 9))
        obyekt(V, F, m)
    def qum(a, b, z0, z1):
        g = Tugun('q'); z = g.n('SeparateXYZ', i0=g.n('TexCoord').outputs['Object']); w = g.n('TexNoise', Vector=g.n('Mapping', i0=g.n('TexCoord').outputs['Object'], Scale=(2, 1, 14)).outputs[0], Scale=3., Detail=4.).outputs[0]
        g.n('OutputMaterial', Surface=g.n('Emission', Color=g.mix(g.ma('ADD', g.ramp(z.outputs[2], z0, z1), g.ma('MULTIPLY_ADD', w, .5, -.25)), lin(a), lin(b))).outputs[0]); return g.m
    h1 = lambda x: -.30 + .10 * sin(x * 2.4 + .7); h2 = lambda x: -.47 + .075 * sin(x * 2.2 + 2.4)
    tepa(h1, .4, qum('#a3421a', '#e28336', -.55, -.2)); tepa(h2, .2, qum('#5a200c', '#b9581f', -.95, -.40)); tepa(lambda x: -.80 + .06 * sin(x * 3 + .5), -.6, qum('#2a0e06', '#6d2a10', -1., -.7))
    def soya(a, b):
        g = Tugun('s'); f = g.n('LayerWeight', Blend=.30).outputs[1]; nr = g.n('SeparateXYZ', i0=g.n('NewGeometry').outputs['Normal']).outputs[2]
        g.n('OutputMaterial', Surface=g.n('Emission', Color=g.mix(g.ma('MULTIPLY', g.ramp(nr, .1, .95), .8), lin(a), lin(b))).outputs[0]); return g.m
    for x, s, k in ((-.60, .285, .1), (-.02, .345, .45), (.64, .42, .8)):
        q = soya('#1c0a05', '#8a3d16')
        Ti.hayvon(f'{Ti.TU}/tuya.glb', None, f'{Ti.TU}/yuk.glb', None, ('egar__egar', 'namat__egar', 'yuk_chap__egar', 'yuk_ong__egar', 'yugan__yugan'), 'yurish-loop', k, bur=pi / 2, loc=(x - .4 * s, .0 - s * .2, h2(x) - .035), s=s, m=q, m2=soya('#2b0d05', '#c0571c'))
    chiz('yol')


def tigh(m, L, w, bukil, qal=.022, uch=.22, ort=.0, n=120):
    """Egri tig': Z bo'ylab, X tomonga bukilgan; ensa (orqa) va dam."""
    def f(u, v):
        t = v; x = bukil * (t ** 2) * L; W = w * (1 - .22 * t) * (1 + ort * math.exp(-((t - .72) / .1) ** 2)); W *= min(1, max(0, (1 - t) / uch)) ** .62
        # kesim: 8 nuqta (ensa qalin, dam ingichka, o'rtada ariqcha)
        P = [(-.5, -.5), (-.42, -1), (-.10, -.55), (.12, -.85), (.5, 0), (.12, .85), (-.10, .55), (-.42, 1), (-.5, .5)]
        k = u * len(P); i = int(k) % len(P); a, b = P[i], P[(i + 1) % len(P)]; e = k - int(k); cx, cy = a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e
        nx = 1 / sqrt(1 + (2 * bukil * t) ** 2); return Vector((x + cx * W * nx, cy * qal * (1 - .6 * t), t * L - cx * W * 2 * bukil * t * nx))
    return tor(f, 36, n, m, True)


def dasta(jz, ch, s=1., gz=1.):
    """Qilich dastasi (shamshir): xoch, charm band, egilgan boshi. (0,0,0) — tig' boshlanishi."""
    L = []
    L.append(tor(lambda u, v: Vector(((v - .5) * .46 * s * gz, 0, -.02 * s)) + Vector((0, cos(u * 2 * pi), sin(u * 2 * pi))) * s * (.026 + .020 * (abs(v - .5) * 2) ** 6 + .016 * math.exp(-((v - .5) / .07) ** 2)), 20, 60, jz, True))
    L.append(shar(1, (0, 0, -.02 * s), (.05 * s, .042 * s, .085 * s), m=jz))
    for z in (-.23, .23): L.append(shar(.045 * s, (z * s * gz, 0, -.02 * s), m=jz))
    pt = [(0, 0, -.04 * s), (.005 * s, 0, -.16 * s), (.0, 0, -.27 * s), (-.05 * s, 0, -.36 * s), (-.12 * s, 0, -.385 * s)]
    L.append(tor(lambda u, v: egri(pt, v) + Vector((cos(u * 2 * pi) * .042, sin(u * 2 * pi) * .034, sin(u * 2 * pi) * 0 + cos(u * 2 * pi) * .02 * v)) * s * (1 + .10 * sin(v * 60)) * (1 - .1 * sin(v * pi)), 24, 90, ch, True))
    L.append(shar(.058 * s, pt[-1], (1.1, .85, .9), m=jz)); return L


def guruh(L, loc, rot, s=1.):
    T = Matrix.Translation(loc) @ rot.to_4x4() @ Matrix.Scale(s, 4); bpy.context.view_layer.update()
    for o in L: o.matrix_world = T @ o.matrix_world


def qilich():
    yangi(az=0, el=4, soya=False, uzoq=9); jz = metall('#e6b04c', '#9c6218', .25); po = metall('#f2f6fa', '#c3ccd6', .34, var=.12, scale=3, ao=.2, metal=.62); ch = mat('#3b1a10', '#1d0a05', .5, ao=.5, aod=.05, qirra=.4, coat=.3); qz = mat('#8f1a16', '#4c0807', .42, var=.3, scale=6, ao=.6, aod=.08, bump=.3, bscale=50, coat=.4)
    L = [tigh(po, 1.5, .125, -.17)] + dasta(jz, ch, 1.1); guruh(L, (.50, -.09, -.40), Matrix.Rotation(-.76, 3, 'Y'))
    # qin
    def f(u, v): t = v; W = .085 * (1 - .28 * t); a = u * 2 * pi; return Vector((.17 * t * t * 1.5 + cos(a) * W, sin(a) * .042, t * 1.5 - cos(a) * W * .34 * t))
    q = [tor(f, 28, 80, qz, True)]
    for a, b in ((-.01, .10), (.24, .30), (.52, .58), (.86, 1.02)): q.append(tor(lambda u, v, a=a, b=b: (lambda p, c: c + (p - c) * (1.14 + (0 if v < .97 else -.6)))(f(u, a + (b - a) * v), Vector((.17 * (a + (b - a) * v) ** 2 * 1.5, 0, (a + (b - a) * v) * 1.5))), 28, 14, jz, True))
    for t in (.27, .55): c = f(.0, t); q.append(arqon([(c.x + .035 + .045 * cos(k), 0, c.z + .045 * sin(k)) for k in [i / 12 * 2 * pi for i in range(12)]], .013, jz, 1, yopiq=True))
    guruh(q, (-.56, .06, -.44), Matrix.Rotation(.76, 3, 'Y')); chiz('qilich')


def yuk():
    yangi(az=-32, el=27); m = mat('#b98d5a', '#87603a', .88, var=.32, scale=3.5, toq=.35, tw=(26, 26), bump=.35, bscale=12, ao=.8, aod=.2, qirra=.5, sheen=.25)
    X, Y = (-.30, .30), (0.,)
    def sh(c, n):
        k = min(abs(c.x - q) for q in X); s = 1 - .10 * math.exp(-(k / .05) ** 2); e = 1 - .09 * math.exp(-(c.y / .05) ** 2)
        q = c + n * (.05 * noise.noise(c * 2.6) + .02 * noise.noise(c * 7)); return Vector((q.x * e, q.y * s, q.z * s * e))
    quti((.66, .44, .36), m, .30, 6, .07, sh, (0, 0, .37)); ar = arqon_m('#d6a862', '#8a5a2a')
    def hal(fn, r=.032): arqon([fn(cos(a), sin(a), 1 / (abs(cos(a)) ** 4.5 + abs(sin(a)) ** 4.5) ** (1 / 4.5)) for a in [i / 40 * 2 * pi for i in range(40)]], r, ar, yopiq=True)
    for x in X: hal(lambda c, s, k: (x, .425 * c * k, max(.012, .37 + .352 * s * k)))
    hal(lambda c, s, k: (.645 * c * k, .0, max(.012, .37 + .362 * s * k)))
    for x in X:  # tugunlar
        shar(.062, (x, .0, .755), (1.1, 1, .75), m=ar); arqon([(x, -.02, .76), (x + .07, -.10, .80), (x + .12, -.17, .74), (x + .10, -.24, .72)], .02, ar)
    # ustiga o'ralgan yo'l-yo'l namat
    im = np.zeros((256, 64, 3), np.float32); R = [('#a3241c', 40), ('#efdcae', 8), ('#1f3a5c', 26), ('#efdcae', 8), ('#d08a24', 18)]; i = 0
    while i < 256:
        for c, w in R: im[i:i + w] = Q.H(c); i += w
    k = mat(img=rasm(im), rough=.85, var=.2, scale=6, ao=.75, aod=.12, sheen=.3, bump=.4, bscale=40, toq=.3, tw=(60, 40))
    o = tor(lambda u, v: Vector(((v - .5) * 1.0, (.15 * (.25 + .75 * u)) * cos(-u * 3.5 * 2 * pi), (.15 * (.25 + .75 * u)) * sin(-u * 3.5 * 2 * pi))), 160, 40, k, qalin=.012); uv = o.data.uv_layers[0].data
    for l in uv: l.uv = (l.uv[0] * 3, l.uv[1])
    o.location = (0, .17, .90); 
    for x in (-.32, .32): arqon([(x, .17 + .165 * cos(a), .90 + .165 * sin(a)) for a in [i / 16 * 2 * pi for i in range(16)]], .022, ar, yopiq=True)
    chiz('yuk')


def soat():
    yangi(az=-18, el=13); yo = yogoch('#96562a', '#542a10', (3, 3, 10)); jz = metall('#e2ab48', '#a56a1c', .28); sh_ = shisha('#f6fbfa', .05); qm = mat('#ffcf66', '#f0a838', .8, var=.12, scale=20, bump=.4, bscale=70, ao=0); qm.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = lin('#f0a030'); qm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .28
    pr = [(0, 0), (.40, 0), (.43, .03), (.415, .06), (.36, .075), (.375, .10), (.33, .12), (0, .12)]
    aylanma(pr, yo, 64, 50); o = aylanma(pr, yo, 64, 50); o.rotation_euler.x = pi; o.location.z = 1.42
    for i in range(4):
        a = i * pi / 2 + .62; aylanma([(0, .08), (.045, .09), (.05, .14), (.028, .18), (.034, .30), (.05, .50), (.03, .66), (.052, .71), (.03, .76), (.05, .92), (.034, 1.12), (.028, 1.24), (.05, 1.28), (.045, 1.33), (0, 1.34)], yo, 20, 90).location = (.335 * cos(a), .335 * sin(a), 0)
    G = [(.0, .125), (.18, .13), (.26, .20), (.275, .32), (.22, .47), (.10, .61), (.042, .68), (.034, .71), (.042, .74), (.10, .81), (.22, .95), (.275, 1.10), (.26, 1.22), (.18, 1.29), (0, 1.295)]
    aylanma(G, sh_, 64, 100); aylanma([(.036, .685), (.055, .69), (.055, .73), (.036, .735)], jz, 32, 12)
    aylanma([(0, .135), (.165, .14), (.235, .205), (.245, .28), (.19, .33), (.10, .42), (.0, .52)], qm, 48, 50); aylanma([(0, .70), (.028, .735), (.09, .815), (.195, .94), (.205, .955), (.10, .915), (0, .87)], qm, 48, 50); arqon([(0, 0, .5), (0, 0, .72)], .0095, qm, 1)
    chiz('soat')


def tezlik():
    yangi(az=78, el=5, soya=True, uzoq=9)
    Ti.hayvon(f'{S}/ot/ot.glb', f'{S}/ot/ot_jiyron.png', f'{S}/ot/anjom.glb', f'{S}/ot/anjom.png', ('yugan__yugan', 'egar_bosh__egar'), 'chopish-loop', SOZ.get('kadr', .30))
    g = Tugun('chang'); lw = g.n('LayerWeight', Blend=.5).outputs[1]; nz = g.n('TexNoise', Vector=g.n('TexCoord').outputs['Object'], Scale=5., Detail=5.).outputs[0]
    f = g.ma('MULTIPLY', g.ramp(g.ma('MULTIPLY_ADD', nz, .5, g.ma('SUBTRACT', .75, lw)), .35, 1.05), .62); d = g.n('BsdfDiffuse', Color=lin('#f3dcb4')).outputs[0]
    g.n('OutputMaterial', Surface=g.n('MixShader', i0=f, i1=g.n('BsdfTransparent').outputs[0], i2=d).outputs[0]); rn = random.Random(8)
    for i in range(20):
        t = i / 19; r = .09 + .13 * t * rn.uniform(.7, 1.2); o = shar(r, (rn.uniform(-.25, .25), .45 + .75 * t, r * .7 + rn.uniform(0, .30) * t), (1, 1.25, .85), m=g.m, seg=30, sh=lambda p, i=i: p * (1 + .28 * noise.noise(p * 2.5 + Vector((i * 3, 0, 0))))); o['soyasiz'] = 1
    for z, a, b in ((1.72, .55, 1.25), (1.02, .95, 1.42), (.74, .80, 1.30)):   # shamol chiziqlari
        cu = tor(lambda u, v: Vector((.0, a + (b - a) * v, z + .02 * sin(v * 3))) + Vector((cos(u * 2 * pi), 0, sin(u * 2 * pi))) * .024 * sin(pi * min(1, v * .9 + .08)) ** .7, 10, 20, nur('#fff0cf', 1.), True); cu['soyasiz'] = 1
    chiz('tezlik')


def xavf():
    yangi(az=26, el=5, soya=False, byust=True, tor=lambda P: (P[:, 2] > 1.30) & (P[:, 2] < 1.85) & (abs(P[:, 0]) < .29))
    Ti.odam('qaroqchi', bosh=(.05, .05, 0)); jz = metall('#e6b04c', '#9c6218', .25); po = metall('#f4f7fa', '#c8d0d9', .32, var=.1, scale=6, ao=.2, metal=.62); ch = mat('#5b2412', '#2c0d05', .5, ao=.5, aod=.03, qirra=.4, coat=.3)
    L = [tigh(po, .40, .078, .34, .012, .5)] + dasta(jz, ch, .36, .8); az = math.radians(26); o = Vector((cos(az), sin(az), 0)); d = Vector((sin(az), -cos(az), 0))
    guruh(L, Vector((0, 0, 1.385)) + o * -.075 + d * .30, (Matrix.Rotation(az, 3, 'Z') @ Matrix.Rotation(.80, 3, 'Y'))); chiz('xavf')


def qol():
    """Qo'l tashlash: ikki o'ng qo'l qisishgan. Ikkinchisi birinchisining Z atrofida 180 gradus burilgani."""
    yangi(az=-6, el=12, soya=False, uzoq=8)
    B = [[(-.02, -.08, .10), (.20, -.095, -.02), (.29, -.07, -.19), (.30, .06, -.245), (.28, .175, -.16), (.262, .20, -.07)],
         [(-.02, -.08, .03), (.15, -.10, -.09), (.205, -.07, -.215), (.215, .06, -.255), (.20, .18, -.16), (.185, .205, -.05)],
         [(-.04, -.08, -.04), (.08, -.095, -.13), (.12, -.06, -.23), (.13, .07, -.255), (.12, .18, -.16), (.108, .20, -.06)],
         [(-.08, -.08, -.10), (.01, -.09, -.16), (.04, -.05, -.23), (.05, .07, -.245), (.045, .165, -.17), (.04, .18, -.10)]]
    bosh = [(-.30, -.06, .06), (-.19, -.05, .18), (-.10, -.02, .245), (-.05, .08, .252), (-.02, .165, .19), (.005, .19, .11)]
    def nay(pt, r0, r1, s=(1, 1), m=None, uchli=True, n=40, bg=()):
        def f(u, v):
            p = egri(pt, v); t = (egri(pt, min(v + .02, 1)) - egri(pt, max(v - .02, 0))).normalized(); a = t.cross(Vector((0, 0, 1)) if abs(t.z) < .8 else Vector((1, 0, 0))).normalized(); b = t.cross(a)
            r = r0 + (r1 - r0) * v; r *= 1 + sum(.10 * math.exp(-((v - q) / .05) ** 2) for q in bg)
            if uchli: r *= sqrt(max(0, 1 - max(0, (v - .90) / .10) ** 2)) * .999 + .001
            return p + a * cos(-u * 2 * pi) * r * s[0] + b * sin(-u * 2 * pi) * r * s[1]
        o = tor(f, 20, n, m, True); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.holes_fill(bm, edges=bm.edges[:], sides=0); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); return o
    def bitta(te, yeng, hosh, bur):
        L = [nay(p, .050 - i * .001 - (.007 if i == 3 else 0), .040 - (.006 if i == 3 else 0), bg=(.38, .72)) for i, p in enumerate(B)] + [nay(bosh, .070, .046, bg=(.55,))]
        L.append(quti((.225, .068, .165), None, .55, 4, .05, loc=(-.17, -.085, -.01), rot=(0, .10, 0)))
        L.append(nay([(-.20, -.08, -.01), (-.36, -.08, -.05), (-.52, -.08, -.12), (-.75, -.08, -.24)], .13, .115, (1.0, .74), uchli=False))
        bpy.context.view_layer.update(); bm = bmesh.new()
        for o in L: me = o.data.copy(); me.transform(o.matrix_world); bm.from_mesh(me); bpy.data.objects.remove(o)
        me = bpy.data.meshes.new('qol'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('qol', me); bpy.context.scene.collection.objects.link(o)
        r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = .0085; r.use_smooth_shade = True; k = o.modifiers.new('k', 'SMOOTH'); k.factor = .5; k.iterations = 7; me.materials.append(te)
        ti = mat('#f0c3a0', '#dba27c', .3, var=.1, ao=.3, aod=.02, coat=.3); X = [o]
        for p, q in [(B[i], .92) for i in range(4)] + [(bosh, .90)]:   # tirnoqlar
            c = egri(p, q); t = (egri(p, 1) - egri(p, .84)).normalized(); nr = Vector((0, 1, 0)); nr = (nr - t * nr.dot(t)).normalized(); yo = t.cross(nr)
            n = shar(1, m=ti, s=(.026, .034, .010), seg=20); n.matrix_world = Matrix.Translation(c + nr * .036) @ Matrix((yo, t, nr)).transposed().to_4x4(); X.append(n)
        E_ = [(-.45, -.08, -.085), (-.55, -.08, -.135), (-.67, -.08, -.20), (-.80, -.08, -.27)]
        def sh(u, v):
            p = egri(E_, v); t = (egri(E_, min(v + .02, 1)) - egri(E_, max(v - .02, 0))).normalized(); a = Vector((0, 1, 0)); b = t.cross(a); r = .172 + .055 * v + .012 * noise.noise(Vector((cos(u * 6.28) * 2, sin(u * 6.28) * 2, v * 7))) + .008 * sin(v * 26); return p + a * cos(u * 2 * pi) * r * .86 + b * sin(u * 2 * pi) * r
        X.append(tor(sh, 64, 60, yeng, True, qalin=.03, uvk=(1, 1))); X.append(tor(lambda u, v: egri(E_, 0) + (sh(u, .16 * v) - egri(E_, .16 * v)) * 1.05 + egri(E_, .16 * v) - egri(E_, 0), 64, 10, hosh, True, qalin=.04))
        X.append(tor(lambda u, v: egri(E_, .97).lerp(sh(u, .97), v), 48, 6, mat('#2a170c', ao=0, var=0), True))
        guruh(X, (0, 0, 0), Matrix.Rotation(bur, 3, 'Z'))
    def yol_(a, b, c):
        im = np.zeros((8, 384, 3), np.float32); im[:] = Q.H(a)
        for i in range(0, 384, 32): im[:, i:i + 5] = Q.H(b); im[:, i + 12:i + 19] = Q.H(c)
        return mat(img=rasm(im), rough=.8, var=.2, scale=8, ao=.7, aod=.1, sheen=.3, bump=.3, bscale=30)
    te = lambda a, b: mat(a, b, .48, var=.14, scale=5, ao=.72, aod=.075, sss=.12, bump=.12, bscale=40, coat=.08)
    bitta(te('#d99a6c', '#c27a50'), mat('#1d6f84', '#124a5c', .8, var=.25, scale=6, ao=.7, aod=.1, sheen=.3, bump=.3, bscale=30), mat('#e59a2e', '#b5521a', .7, ao=.6, aod=.06), 0)
    bitta(te('#b87448', '#9a5832'), yol_('#8f1f1c', '#e8c878', '#1f5a3c'), mat('#e8d3a0', '#c49b58', .7, ao=.6, aod=.06), pi); chiz('qol')


def parvarish():
    yangi(az=-16, el=42); te = metall('#b4bac2', '#6d675f', .38, var=.35, scale=7, ao=.65, aod=.1, bump=.35, bscale=16)
    def tq(u, v):
        t = (v - .5) * 2; a = pi / 2 + t * 2.45; R = .40 + .03 * cos(a * 2); w = .085 * (1 - .28 * abs(t) ** 2); P = [(-1, -.8), (-1, .8), (-.85, 1), (.15, 1), (.3, .55), (.45, .55), (.6, 1), (.9, 1), (1, .8), (1, -.8), (.9, -1), (-.9, -1)]; k = u * len(P); i = int(k) % len(P); p, q = P[i], P[(i + 1) % len(P)]; e = k - int(k); cx, cz = p[0] + (q[0] - p[0]) * e, p[1] + (q[1] - p[1]) * e
        s = 1 if abs(t) < .985 else .55; r = R + cx * w * s; return Vector((r * cos(a) * .92, r * sin(a) * 1.1, .035 + cz * .035 * s))
    L = [tor(tq, 48, 120, te, True)]; mx = mat('#1c1613', rough=.6, var=.1, ao=.2); mi = metall('#c9ccd0', '#8a8a88', .3)
    for t in (-.72, -.48, -.25, .25, .48, .72): a = pi / 2 + t * 2.45; R = .40 + .03 * cos(a * 2) + .03; o = quti((.022, .013, .012), mx, .2, 2, loc=(R * cos(a) * .92, R * sin(a) * 1.1, .070), rot=(0, 0, a)); L.append(o)
    guruh(L, (-.27, .26, .16), Matrix.Rotation(.45, 3, 'X') @ Matrix.Rotation(-.40, 3, 'Z'))
    # cho'tka
    yo = yogoch('#a8602c', '#5f3012', (1.5, 10, 10)); L = []
    L.append(quti((.44, .165, .055), yo, .55, 5, .1, lambda c, n: c + Vector((0, 0, .03 * (1 - (c.x / .44) ** 2))), (0, 0, .235))); ch = mat('#6b2e14', '#3b1507', .5, ao=.6, aod=.06, qirra=.5, coat=.3, bump=.3, bscale=30)
    L.append(tor(lambda u, v: Vector(((v - .5) * .20 + .0, -.20 * cos(u * pi), .235 + .125 * sin(u * pi) ** .7)), 30, 10, ch, qalin=.02))
    for x in (-.075, .075):
        for s in (-1, 1): L.append(shar(.016, (x, s * .185, .285), m=metall('#e6b04c', '#9c6218')))
    rg = np.random.default_rng(2); n = 11000; x, y = rg.uniform(-1, 1, n), rg.uniform(-1, 1, n); k = (np.abs(x) ** 3 + np.abs(y) ** 3) < .93; x, y = x[k], y[k]; P = np.stack([x * .42, y * .15, np.full(len(x), .20)], 1)
    L.append(tola(P, np.stack([x * .22, y * .30, np.full(len(x), -1.)], 1), .19, .0034, somon_m(.5), 0, sepil=.035, ranglar=['#3a2414', '#5c3b20', '#20120a', '#7a5230'], uchi=.7, qism=4))
    guruh(L, (.22, -.34, .0), Matrix.Rotation(.42, 3, 'Z')); chiz('parvarish')


HAMMASI = [savdo, saroy, kundalik, xarita, yol, qilich, yuk, tanga, soat, tezlik, xavf, qol, parvarish]
