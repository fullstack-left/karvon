# Mollar va zaxira
from umumiy import *
import naqsh as Q

BOZ = '#c29a68'; BOZ2 = '#946c42'


def qop_m(a=BOZ, b=BOZ2, tw=(100, 62)): return mat(a, b, .85, var=.3, scale=3, toq=.55, tw=tw, bump=.25, bscale=14, qirra=.5, sheen=.3, aod=.22, ao=.8)


def arqon_m(a='#b98f55', b='#7c5629'): return mat(a, b, .8, var=.35, scale=9, bump=.5, bscale=60, ao=.85, aod=.08, qirra=.3)


def tuz():
    yangi(az=-20, el=30)
    q = qop(.5, .62, qop_m(), 3, .84, .06, .05)
    m = mat('#f4f0ec', '#e7c9bf', .28, var=.12, scale=2.2, bump=.35, bscale=9, ao=.55, aod=.2, qirra=.9, sss=.25, coat=.35)
    J = [((-.18, -.12, .68), .25, 1), ((.2, -.16, .66), .23, 2), ((.02, .2, .72), .26, 3), ((-.3, .2, .62), .2, 4), ((.32, .16, .62), .2, 5),
         ((.02, -.02, .92), .23, 6), ((-.52, -.42, .16), .19, 8), ((.42, -.56, .17), .2, 9), ((.02, -.66, .11), .13, 12), ((.68, -.34, .09), .1, 13)]
    for l, r, s in J:
        tosh(l, m, s, 13, r * .10, 2, r * .10, 5 / max(r * 4, .5), (r, r * .86, r * .8))
    # mayda bo'laklar
    for i in range(16):
        a = random.uniform(3.4, 6.1); d = random.uniform(.66, .86); r = random.uniform(.018, .04)
        tosh((cos(a) * d, sin(a) * d, r * .7), m, 30 + i, 9, r * .1, 0, 0, 3, (r, r, r * .8))
    chiz('tuz')


def ipak():
    yangi(az=-47, el=25)
    W = 1.0
    def im(a, b, c):
        g = Tugun('ipak'); lw = g.n('LayerWeight', Blend=.45).outputs[1]
        uv = g.n('TexCoord').outputs['UV']; nz = g.n('TexNoise', Vector=g.n('Mapping', i0=uv, Scale=(2.5, 60, 1)).outputs[0], Scale=6., Detail=3.).outputs[0]
        r = g.mix(g.ramp(lw, .1, .85), lin(a), lin(b)); a_ = g.n('AmbientOcclusion', {'samples': 5}, Distance=.16).outputs['AO']
        r = g.mix(g.n('MapRange', i0=a_, i1=.05, i2=.75).outputs[0], lin(c), r)
        p = g.n('BsdfPrincipled', Base_Color=r, Metallic=.45, Roughness=g.n('MapRange', i0=nz, i1=.3, i2=.7, i3=.22, i4=.36).outputs[0], Anisotropic=.75)
        p.inputs['Sheen Weight'].default_value = .5; p.inputs['Sheen Tint'].default_value = lin(b)
        p.inputs['Specular IOR Level'].default_value = .8
        g.t.links.new(g.n('Tangent', {'direction_type': 'UV_MAP'}).outputs[0], p.inputs['Tangent'])
        g.t.links.new(g.n('Bump', Strength=.12, Distance=.01, Height=nz).outputs[0], p.inputs['Normal'])
        g.n('OutputMaterial', Surface=p.outputs[0]); return g.m
    yog = mat('#8a5a2e', '#5b3517', .5, cho=(1, 12, 12), qirra=.4)

    def top(cy, cz, r, m, oxir=None, bur=0., sd=0, amp=.035, dx=0.):
        """X o'qi bo'ylab ipak to'pi; oxir — ochilib tushgan uchi (y,z nuqtalar)."""
        n0 = 200; yo = []; aylan = 6
        for i in range(n0 + 1):
            t = i / n0; a = bur - (1 - t) * aylan * 2 * pi; rr = r * (.22 + .78 * t)
            yo.append((cy + rr * cos(a), cz + rr * sin(a)))
        n1 = 0
        if oxir:
            n1 = 110; p = [Vector((0, *yo[-14])), Vector((0, *yo[-1]))] + [Vector((0, *q)) for q in oxir]
            yo += [tuple(egri(p, (1 + (len(p) - 2) * (k / n1)) / (len(p) - 1)))[1:] for k in range(1, n1 + 1)]
        N = len(yo) - 1
        def f(u, v):
            i = round(u * N); y, z = yo[i]; x = (v - .5) * W; k = max(0, (i - n0) / max(n1, 1))
            b = noise.noise(Vector((x * 2.4 + sd, i * .012, sd))) * .012 * (i / n0)
            dy, dz = (y - cy, z - cz); l = max(1e-3, sqrt(dy * dy + dz * dz))
            if k > 0:
                g_ = k ** .8; w = sin(x * 17 + sd + sin(k * 4) * .6 + x * x * 3) * .6 + sin(x * 9.5 + 1 + k * 1.5) * .5
                nx = yo[max(i - 1, 0)]; tx, tz = y - nx[0], z - nx[1]; L = max(1e-4, sqrt(tx * tx + tz * tz)); ny, nz = -tz / L, tx / L
                if nz < 0 and abs(nz) > .5: ny, nz = -ny, -nz
                if ny > 0: ny, nz = -ny, abs(nz)
                h = amp * g_ * (w + 1.0)
                return Vector((x * (1 + .10 * g_) + .05 * g_ * sin(k * 5), y + ny * h, z + abs(nz) * h))
            return Vector((x + .02 * noise.noise(Vector((i * .05, v * 3, sd))), y + dy / l * b, z + dz / l * b))
        bosh = set(bpy.data.objects); tor(f, N, 90, m, qalin=.004, uvk=(1, 1))
        o = tor(lambda u, v: Vector(((v - .5) * (W + .14), cy + r * .2 * cos(u * 2 * pi), cz + r * .2 * sin(u * 2 * pi))), 24, 2, yog, True)
        for s in (-1, 1): d2 = tor(lambda u, v: Vector((s * (W + .14) / 2, cy + r * .2 * v * cos(u * 2 * pi), cz + r * .2 * v * sin(u * 2 * pi))), 24, 2, yog, True)
        for q in set(bpy.data.objects) - bosh: q.location.x += dx
    R = .27
    top(R + .01, R, R, im('#f0b020', '#ffe89a', '#8a5206'), bur=pi / 2, sd=2, dx=-.13)
    top(0, R * (1 + sqrt(3)) + .01, R, im('#c01226', '#ff7468', '#4a0410'), bur=pi / 2, sd=1)
    top(-R, R, R, im('#0a8296', '#86f2ea', '#03303f'), oxir=[(-2.08 * R, .8 * R), (-2.25 * R, .3 * R), (-2.7 * R, .03), (-3.4 * R, .012), (-4.3 * R, .012)], bur=pi * .92, sd=3, amp=.055)
    chiz('ipak')


def gilam():
    yangi(az=-24, el=36)
    im = rasm(Q.gilam()); m = mat(img=im, rough=.9, var=.12, scale=7, sheen=.35, bump=.5, bscale=90, ao=.6, aod=.2)
    W, L, R = 1.0, .92, .215; yo = []; q = .026
    for i in range(41): yo.append((-L + L * i / 40 - .0, q + .006 * sin(i * .5)))
    ay = 3.2; n = 230
    for i in range(1, n + 1):
        t = i / n; a = -pi / 2 + t * ay * 2 * pi; r = R * (1 - .72 * t); yo.append((0 + r * cos(a), R + q + r * sin(a) * 1))
    s = [0]
    for i in range(1, len(yo)): s.append(s[-1] + math.dist(yo[i], yo[i - 1]))
    N = len(yo) - 1
    def f(u, v):
        i = round(u * N); y, z = yo[i]; x = (v - .5) * W
        k = max(0, 1 - i / 40)
        return Vector((x, y, z + .02 * k * (1 + sin(x * 5 + 1)) * (i < 41) + .012 * noise.noise(Vector((x * 3, i * .06, 0)))))
    o = tor(f, N, 60, m, qalin=.03, off=0); uv = o.data.uv_layers[0].data
    U = np.empty(len(uv) * 2, np.float32); uv.foreach_get('uv', U); U = U.reshape(-1, 2)
    D = np.interp(U[:, 0] * N, np.arange(N + 1), s) / 1.34; uv.foreach_set('uv', np.stack([U[:, 1], D], 1).astype(np.float32).ravel())
    # popuk
    k = 420; x = np.linspace(-.5, .5, k) * W; P = np.stack([x, np.full(k, -L), np.full(k, .035)], 1); P[:, 2] += .02 * (1 + np.sin(x * 5 + 1))
    g = np.round(x * 21) / 21 - x
    tola(P, np.stack([g * 3.2, np.full(k, -1.), np.full(k, .0)], 1), .13, .0065, somon_m(.8), .45, sepil=.05, ranglar=['#efe0bd', '#d8c195', '#f7ecd2'], uchi=.6)
    chiz('gilam')


def sopol():
    yangi(az=-16, el=24)
    m = lambda i, p='UV': mat(img=i, rough=.16, var=.06, scale=3, ao=.4, aod=.3, coat=.9, bump=.05, bscale=5)
    ust = rasm(Q.sopol()); yon = rasm(Q.sopol_yon())
    def idish(prof, R, ich, tash, loc, rot, npr=70, chk=None):
        o = aylanma(prof, None, 96, npr); n = len(prof); me = o.data
        me.materials.append(m(ust)); me.materials.append(m(yon))
        uv = me.uv_layers[0].data
        z0, z1 = min(p[1] for p in prof), max(p[1] for p in prof)
        for p in me.polygons:
            t = (p.index // 96) / npr; ic = t > chk
            p.material_index = 0 if ic else 1
            for l in p.loop_indices:
                c = me.vertices[me.loops[l].vertex_index].co
                if ic: uv[l].uv = (.5 + c.x / R * .5, .5 + c.y / R * .5)
                else: uv[l].uv = (uv[l].uv[0] * 1.0, (c.z - z0) / (z1 - z0))
        o.location = loc; o.rotation_euler = rot; return o
    # lagan: tik suyangan
    P = [(.0, .0), (.24, .0), (.26, .03), (.45, .055), (.62, .12), (.66, .15), (.655, .165), (.60, .145), (.44, .085), (.26, .055), (0, .05)]
    idish(P, .66, 0, 0, (.12, .28, .635), (math.radians(74), 0, math.radians(6)), chk=.56)
    # kosa
    B = [(0, 0), (.17, 0), (.175, .05), (.28, .10), (.385, .23), (.42, .37), (.41, .385), (.395, .37), (.36, .24), (.26, .125), (.12, .085), (0, .08)]
    idish(B, .42, 0, 0, (-.24, -.36, 0), (0, 0, 0), chk=.53)
    chiz('sopol')


def qogoz():
    yangi(az=-32, el=33)
    m = mat('#f3e6c6', '#e2cd9c', .55, var=.1, scale=2.5, ao=.6, aod=.14, qirra=.4, sheen=.2); rn = random.Random(3)
    z = 0
    for i in range(17):
        h = rn.uniform(.016, .026); a, b = .64 + rn.uniform(-.02, .02), .46 + rn.uniform(-.018, .018); s = i * 1.7; bk = rn.uniform(.0, .02) + (.05 if i == 16 else 0)
        f = lambda u, v: Vector(((u - .5) * 2 * a + .008 * noise.noise(Vector((v * 14, s, 0))) * (abs(u - .5) * 2) ** 6, (v - .5) * 2 * b + .008 * noise.noise(Vector((u * 14, s, 5))) * (abs(v - .5) * 2) ** 6,
                                 bk * (max(0, (u - .5) * 2) * max(0, (.5 - v) * 2)) ** 3 - .02 * (z > .2) * cos((u - .5) * pi) * cos((v - .5) * pi)))
        o = tor(f, 40, 30, m, qalin=h * .86); o.location = (rn.uniform(-.018, .018), rn.uniform(-.018, .018), z + h); o.rotation_euler.z = rn.uniform(-.03, .03); z += h
    ip = mat('#a5281c', '#6d120d', .7, var=.3, scale=12, ao=.7, aod=.06); t = .022; e = .012; Z = z + e - .012
    for q in (0, 1):
        w, l = (.46, .02) if q == 0 else (.64, -.02)
        pt = [(-w - t, -.02), (-w - t, Z * .5), (-w - t + .01, Z - .005), (-w + .05, Z + .008), (-w * .5, Z - .004), (0, Z - .008), (w * .5, Z - .004), (w - .05, Z + .008), (w + t - .01, Z - .005), (w + t, Z * .5), (w + t, -.02)]
        k = -.30 if q == 0 else -.02
        arqon([(k, a, b) if q == 0 else (a, k, b) for a, b in pt], .021, ip)
    # ustidagi o'rama va muhr
    r = .105; n = 150
    def o_(u, v):
        t_ = u * 4.2; rr = r * (.42 + .58 * t_ / 4.2); a = -t_ * 2 * pi - .6; x = (v - .5) * 1.16
        return Vector((x, rr * cos(a), rr * sin(a)))
    o = tor(o_, n, 20, m, qalin=.006); o.location = (.1, .06, Z + r + .02); o.rotation_euler = (0, 0, .52)
    for k in (-.05, .05):
        c, s = cos(.52), sin(.52); arqon([(.1 + k * c - (r + .012) * cos(a) * s, .06 + k * s + (r + .012) * cos(a) * c, Z + r + .02 + (r + .012) * sin(a)) for a in [i / 14 * 2 * pi for i in range(14)]], .016, ip, yopiq=True)
    mu = mat('#b3151a', '#7c0a0e', .3, var=.2, scale=8, coat=.6, ao=.5, aod=.05)
    q = shar(.07, (.06, -.05, Z + r + .02), (1, .4, 1), (.25, 0, .52), mu); chiz('qogoz')


def moyna():
    yangi(az=-30, el=28, spp=36); so = soch_m(.32)
    T = [((.62, .46, .12), .0, ['#4a2c1a', '#6a4226', '#2c1810', '#80532f'], 1, -.05), ((.56, .41, .12), .26, ['#efe9de', '#cfc6b8', '#ffffff', '#b5a998'], 2, .07), ((.53, .38, .125), .52, ['#c4541a', '#e27a2c', '#a8420f', '#f09a48'], 3, -.03)]
    for s, z, rg, sd, bu in T:
        o = quti(s, mat(rg[0], rg[1], .9, ao=.8), .42, 5, .06, lambda c, n: c + n * .03 * noise.noise(c * 3 + Vector((sd * 7, 0, 0))), (0, 0, z + s[2]), (0, 0, bu))
        tuk(o, 15000, .092, .0042, so, 1.0, sepil=.28, ranglar=rg, seed=sd, qism=5, yoy=lambda P, N: np.stack([np.full(len(P), .25), -.55 - .2 * np.abs(N[:, 1]), np.full(len(P), -.55)], 1))
    # dum: yuqorigi teridan osilgan
    pt = [(.20, -.30, .80), (.22, -.47, .76), (.24, -.58, .56), (.27, -.62, .32), (.33, -.68, .11)]
    def d(u, v):
        p = egri(pt, v); r = .02 + .06 * max(0, sin(min(v * 1.05, 1) * pi)) ** .6; a = -u * 2 * pi; return p + Vector((r * cos(a), r * sin(a) * .8, r * .3 * sin(a)))
    o = tor(d, 24, 30, mat('#b5541c'), True)
    al = lambda P: (P[:, 2] < .27)
    tuk(o, 6500, .10, .0042, so, 1.1, (.05, -.12, -1), .25, ['#c4541a', '#e27a2c', '#9a3a10'], 9, 6, lambda P, N: ~al(P)); tuk(o, 5000, .10, .0042, so, 1.1, (.05, -.12, -1), .25, ['#f7efe2', '#e5d8c4'], 10, 6, lambda P, N: al(P))
    ar = arqon_m('#d8b070', '#8a5f30')
    arqon([(-.27, .53 * cos(a) / (abs(cos(a)) ** 4 + abs(sin(a)) ** 4) ** .25, max(.02, .42 + .425 * sin(a) / (abs(cos(a)) ** 4 + abs(sin(a)) ** 4) ** .25)) for a in [i / 32 * 2 * pi for i in range(32)]], .03, ar, yopiq=True)
    chiz('moyna')


def boshoq(asos, uch, m_d, m_p, uz=.42, sd=0):
    """Bug'doy boshog'i: poya, ikki-uch qator don, qiltiq."""
    a, b = Vector(asos), Vector(uch); d = (b - a).normalized(); yon = d.cross(Vector((.3, -1, .2))).normalized(); y2 = d.cross(yon)
    eg = [a, a.lerp(b, .5) + yon * .02, b - d * uz * .98, b]; arqon(eg, .011, m_p, 1)
    P, N = [], []; do = shar(1, m=m_d, s=(.42, .36, 1), seg=16, sh=lambda p: Vector((p.x * (1 - .28 * p.z), p.y * (1 - .28 * p.z), p.z))); do.hide_render = True
    for i in range(11):
        t = i / 10; c = b - d * uz * (1 - t); k = .052 * (1 - .35 * t) * (.75 + .25 * min(1, t * 5))
        for j in range(3):
            q = j * 2 * pi / 3 + (i % 2) * pi / 3; o_ = (yon * cos(q) + y2 * sin(q)); ax = (d * 1. + o_ * .42).normalized()
            n = nusxa(do, c + o_ * k * .62, ax.to_track_quat('Z', 'Y').to_euler(), k); P.append(tuple(c + o_ * k * .6 + ax * k * .8)); N.append(tuple(ax))
    tola(P * 2, N * 2, .26, .0032, m_p, .1, (0, 0, -.2), .1, seed=sd, uchi=.3)


def don():
    yangi(az=-18, el=30); q = qop(.5, .66, qop_m(), 5, .84, .06, .05)
    m = mat('#dd9f35', '#b9701c', .42, var=.25, scale=30, ao=.7, aod=.05, coat=.25); do = shar(1, m=m, s=(.5, .42, 1), seg=16, sh=lambda p: Vector((p.x, p.y + (.16 * math.exp(-(p.x * 5) ** 2) if p.y < 0 else 0), p.z))); do.hide_render = True
    shar(1, (0, 0, .52), (.43, .43, .2), m=mat('#a86a1e'))
    rn = random.Random(1)
    for i in range(900):
        a, d = rn.uniform(0, 2 * pi), sqrt(rn.random()) * .43; z = .52 + .2 * sqrt(max(0, 1 - (d / .435) ** 2)) + rn.uniform(-.008, .014)
        nusxa(do, (d * cos(a), d * sin(a), z), (pi / 2 + rn.uniform(-.5, .5), rn.uniform(-.5, .5), rn.uniform(0, 6)), .034)
    for i in range(46):
        a, d = rn.uniform(3.5, 5.6), rn.gauss(.70, .06); nusxa(do, (d * cos(a), d * sin(a), .014), (pi / 2, 0, rn.uniform(0, 6)), .034)
    p = mat('#d9b25a', '#b98a35', .6, ao=.4); g = mat('#e8b044', '#c98422', .45, ao=.65, aod=.05, coat=.2)
    for a, b, s in (((.34, -.52, .0), (-.42, -.50, .62), 1), ((.42, -.50, .0), (.02, -.56, .80), 2), ((.5, -.46, 0), (.50, -.48, .76), 3)): boshoq(a, b, g, p, .44, s)
    chiz('don')


def meva():
    yangi(az=-20, el=38); n = 34; qa = 9
    s = mat('#b07a3c', '#744619', .6, var=.35, scale=8, ao=.85, aod=.07, qirra=.6, coat=.15, bump=.3, bscale=50, )
    pr = [(.02, 0), (.40, 0), (.50, .05), (.585, .2), (.64, .36), (.60, .37), (.54, .2), (.45, .07), (.02, .05)]
    def sh(a, t, r, z):
        if z < .02 or t > .62: return r, z
        q = z / .36 * qa; k = int(q); w = abs(sin(q * pi)) ** .6; r += .02 * w * (.5 + .75 * sin(a * n / 2 + k * pi)); return r, z
    aylanma(pr, s, 288, 170, sh=sh)
    ar = [(.63 * cos(a), .63 * sin(a), .372) for a in [i / 40 * 2 * pi for i in range(40)]]; arqon(ar, .036, s, 3, yopiq=True)
    rn = random.Random(2); shar(1, (0, 0, .2), (.52, .52, .14), m=mat('#4a2c14'))
    mo = mat('#f08a1c', '#d85c0c', .38, var=.2, scale=3, ao=.6, aod=.09, sss=.12, coat=.35, bump=.3, bscale=8)
    def orik(p, k):   # quritilgan o'rik: yassi, o'rtasi botiq, cheti burishgan
        d = sqrt(p.x ** 2 + p.y ** 2); c = Vector((k * 5, 0, 0)); a = math.atan2(p.y, p.x); z = p.z * (1 - .62 * math.exp(-(d / .42) ** 2)) + .10 * noise.noise(Vector((p.x * 2, p.y * 2, k * 3)))
        r_ = 1 + .10 * noise.noise(Vector((cos(a) * 1.5, sin(a) * 1.5, k * 4))) + .035 * sin(a * 9 + k); return Vector((p.x * r_, p.y * r_, z))
    O = [shar(.125, (0, 0, -9), (1, .92, .52), m=mo, sh=lambda p, k=k: orik(p, k)) for k in range(4)]
    my = mat('#b98a56', '#7b4e25', .6, var=.35, scale=6, ao=.85, aod=.05, qirra=.5)
    def yo(p, k):
        d = p.normalized(); c = Vector((k * 9, 0, 0)); v = abs(noise.noise(d * 2.6 + c)) * .16 + noise.noise(d * 5 + c) * .05; cz = math.exp(-(d.x * 9) ** 2) * .09; return p * (1 - v + cz) * (1 + .1 * max(0, d.z) ** 4)
    Y = [shar(.125, (0, 0, -9), (.95, 1, 1.05), m=my, seg=56, sh=lambda p, k=k: yo(p, k)) for k in range(3)]
    mm = mat('#3a1524', '#1f0a12', .3, var=.3, scale=12, ao=.5, aod=.04, coat=.4)
    M = [shar(.05, (0, 0, -9), (.75, .75, 1.15), m=mm, seg=28, sh=lambda p, k=k: p * (1 - .3 * abs(noise.noise(p * 3 + Vector((k * 4, 0, 0)))))) for k in range(3)]
    for o in O + Y + M: o.hide_render = True
    def sol(L, soni, jo, masshtab, yot, z0):
        q = []; ur = 0
        while len(q) < soni and ur < 6000:
            ur += 1; x, y = jo(rn); z = z0 + .11 * (1 - (x * x + y * y) / .3)
            if all((x - a) ** 2 + (y - b) ** 2 + (z - c) ** 2 > masshtab ** 2 for a, b, c in q):
                q.append((x, y, z)); nusxa(rn.choice(L), (x, y, z + rn.uniform(-.01, .02)), (rn.uniform(-yot, yot) - y * .5, rn.uniform(-yot, yot) + x * .5, rn.uniform(0, 6)))
    def sek(a0, a1, r0=.05, r1=.49): return lambda g: (lambda a, d: (d * cos(a), d * sin(a)))(g.uniform(a0, a1), sqrt(g.uniform(r0 ** 2, r1 ** 2)))
    for dz in (0, .06): sol(O, 26, sek(1.75, 4.75), .135, .28, .28 + dz)
    sol(Y, 9, sek(-.35, 1.75, .12, .43), .2, 1.5, .34); sol(M, 130, sek(4.7, 5.95), .052, 1.4, .29); sol(M, 90, sek(4.7, 5.95), .055, 1.4, .33)
    nusxa(O[1], (-.52, -.62, .05), (.1, .1, 1)); nusxa(Y[1], (.62, -.46, .118), (1, .3, 1)); nusxa(O[2], (-.33, -.74, .05), (0, .1, 3))
    for i in range(7): nusxa(M[i % 3], (.12 + rn.uniform(-.12, .2), -.72 + rn.uniform(-.08, .06), .035), (1.5, 0, rn.uniform(0, 6)))
    chiz('meva')


def chinni():
    yangi(az=-16, el=17)
    m = lambda i: mat(img=i, rough=.12, var=0, ao=.38, aod=.25, coat=1, sss=.0); im = rasm(Q.chinni())
    P = [(.0, .0), (.20, .0), (.205, .04), (.215, .12), (.30, .30), (.385, .52), (.40, .70), (.33, .87), (.19, .97), (.135, 1.06), (.13, 1.18), (.165, 1.29), (.215, 1.345), (.205, 1.355), (.15, 1.29), (.11, 1.18), (.11, 1.0), (.02, .98)]
    def uvz(o, z0, z1, k=1.):
        uv = o.data.uv_layers[0].data
        for l in o.data.loops: uv[l.index].uv = (uv[l.index].uv[0] * k, (o.data.vertices[l.vertex_index].co.z - z0) / (z1 - z0))
    o = aylanma(P, m(im), 96, 110); uvz(o, 0, 1.355); o.location = (.1, .15, 0); o.rotation_euler.z = .55
    ic = rasm(Q.chinni_ich()); yo = rasm(Q.sopol_yon(fon='#f7f8f7', kuch='#1b3f9e', och='#8fb0e6', n=14))
    B = [(0, 0), (.10, 0), (.105, .04), (.17, .08), (.235, .17), (.26, .27), (.25, .275), (.225, .18), (.16, .095), (0, .07)]
    o = aylanma(B, None, 72, 60); me = o.data; me.materials.append(m(ic)); me.materials.append(m(yo)); uv = me.uv_layers[0].data
    for p in me.polygons:
        i = p.index // 72 / 60 > .60; p.material_index = 0 if i else 1
        for l in p.loop_indices:
            c = me.vertices[me.loops[l].vertex_index].co; uv[l].uv = (.5 + c.x / .52, .5 + c.y / .52) if i else (uv[l].uv[0], c.z / .275)
    o.location = (-.36, -.32, 0); chiz('chinni')


def ziravor():
    yangi(az=-14, el=34); rn = random.Random(5)
    def kukun(a, b): return mat(a, b, .95, var=.25, scale=9, bump=.9, bscale=45, ao=.5, aod=.12, sheen=.3)
    for x, y, a, b, s, w in ((-.43, .12, '#f2ae12', '#cf7d06', 2, '#c9a26a'), (.43, .14, None, None, 4, '#8d6b46'), (0, -.42, '#c21d10', '#8a0d08', 7, '#b18a58')):
        qop(.33, .34, qop_m(w, BOZ2, (70, 32)), s, .92, .05, .035, (x, y, 0), ich=.05)
        if a:
            def f(p, s=s): d = sqrt(p.x ** 2 + p.y ** 2); return Vector((p.x, p.y, p.z * (1.0 - .0 * d))) + Vector((0, 0, .06 * noise.noise(p * 3 + Vector((s, 0, 0)))))
            aylanma([(0.29, -.02), (.29, .02), (.21, .11), (.12, .215), (.045, .29), (.0, .305)], kukun(a, b), 72, 40, sh=lambda a_, t, r, z, s=s: (r * (1 + .05 * noise.noise(Vector((cos(a_) * 2, sin(a_) * 2, z * 6 + s)))), z + .012 * noise.noise(Vector((cos(a_) * r * 14, sin(a_) * r * 14, s))))).location = (x, y, .27)
        else:
            q = [shar(.036, (0, 0, -9), m=mat('#241c18', '#0c0908', .5, var=.4, scale=20, ao=.7, aod=.04, qirra=.25), seg=26, sh=lambda p, k=k: p * (1 - .22 * abs(noise.noise(p * 3.2 + Vector((k * 3, 0, 0)))))) for k in range(3)]
            for o in q: o.hide_render = True
            shar(1, (x, y, .29), (.28, .28, .17), m=mat('#1a1513'))
            for i in range(420):
                an, d = rn.uniform(0, 2 * pi), sqrt(rn.random()) * .285; nusxa(rn.choice(q), (x + d * cos(an), y + d * sin(an), .30 + .19 * (1 - (d / .29) ** 1.6) + rn.uniform(-.01, .01)), (rn.uniform(0, 6), rn.uniform(0, 6), 0))
            for i in range(9): nusxa(rn.choice(q), (.42 + rn.uniform(-.1, .22), -.38 + rn.uniform(-.14, .08), .032), (rn.uniform(0, 6), 1, 0))
    d = mat('#8f4a20', '#5b2a10', .65, cho=(1.5, 10, 10), ao=.7, aod=.06, qirra=.4)  # dolchin
    for k, (x, y, z, r) in enumerate(((-.50, -.50, .05, .5), (-.44, -.60, .05, .42), (-.47, -.55, .125, .30))):
        o = tor(lambda u, v: Vector(((v - .5) * .46, (.048 - .034 * (abs(u - .5) * 2)) * cos(u * 3.4 * pi), (.048 - .034 * (abs(u - .5) * 2)) * sin(u * 3.4 * pi))), 60, 8, d, qalin=.006); o.location = (x, y, z); o.rotation_euler.z = -r - .25
    chiz('ziravor')


def paxta():
    yangi(az=-30, el=27); L = [-.30, .30]
    def sh(c, n):
        k = min(abs(c.x - q) for q in L); s = 1 - .11 * math.exp(-(k / .055) ** 2)
        kk = abs(c.y); s2 = 1 - .10 * math.exp(-(kk / .05) ** 2) * (abs(c.x) > .5)
        q = c + n * (.10 * abs(noise.noise(c * 2.7 + Vector((3, 1, 0)))) + .045 * abs(noise.noise(c * 6)) - .03); return Vector((q.x * s2, q.y * s, q.z * s))
    m = mat('#fffdf7', '#f7f0e2', .95, var=.04, scale=5, ao=.5, aod=.10, sheen=.3, bump=.25, bscale=14, sss=.15)
    o = quti((.66, .42, .38), m, .38, 6, .05, sh, (0, 0, .39)); t = somon_m(.9)
    tuk(o, 9000, .035, .0016, t, .3, sepil=.9, ranglar=['#ffffff', '#fffaf0'], seed=3, qism=5, burma=1.1)
    ar = arqon_m()
    def halqa(x):
        p = []
        for i in range(36):
            a = i / 36 * 2 * pi; c, s = cos(a), sin(a); k = 1 / (abs(c) ** 3.2 + abs(s) ** 3.2) ** (1 / 3.2); p.append((x + .012 * sin(a * 3), .405 * c * k, max(.015, .39 + .375 * s * k)))
        arqon(p, .036, ar, yopiq=True)
    for x in L: halqa(x)
    # oldida ochilgan ko'sak
    ch = mat('#8a5a2c', '#5a3416', .7, ao=.6, aod=.08, qirra=.5); r2 = mat('#fffdf7', '#f7f0e2', .95, var=.04, ao=.45, aod=.08, sheen=.3, bump=.25, bscale=20, sss=.15)
    for cx, cy, s, bu in ((-.20, -.72, 1., .2), (.30, -.66, .8, 1.1)):
        for i in range(4):
            a = bu + i * pi / 2; l = shar(.135 * s, (cx + .095 * s * cos(a), cy + .095 * s * sin(a), .16 * s), (1, .85, .95), (0, 0, a), r2, 32, lambda p: p * (1 + .22 * noise.noise(p * 2.3) + .08 * noise.noise(p * 6)))
            tuk(l, 900, .035 * s, .0016, t, .2, sepil=.9, ranglar=['#ffffff', '#fffaf0'], seed=20 + i, burma=1.1)
            a += pi / 4
            bg = tor(lambda u, v: Vector(((.02 + .27 * v) * s, (u - .5) * .17 * s * sin(pi * min(1, v * .92 + .08)) ** .8, (.02 + .16 * v ** 1.6 + .10 * (abs(u - .5) * 2) ** 2 * sin(pi * v)) * s)), 10, 14, ch, qalin=.012); bg.location = (cx, cy, 0); bg.rotation_euler.z = a
    chiz('paxta')


def suv():
    yangi(az=-14, el=15)
    m = mat('#9a5426', '#5e2b10', .48, var=.35, scale=3, ao=.75, aod=.2, qirra=.7, bump=.35, bscale=26, coat=.25)
    P = [(0, 0), (.22, .015), (.42, .12), (.50, .33), (.44, .56), (.30, .74), (.17, .86), (.105, .96), (.095, 1.03), (.125, 1.08), (.125, 1.11), (.08, 1.115), (0, 1.1)]
    def sh(a, t, r, z):
        k = max(0, min(1, (z - .45) / .5)); r *= 1 + .16 * k * (z < 1.05) * sin(a * 11 + 2 * noise.noise(Vector((z * 3, 0, 0)))) * .7 + .05 * noise.noise(Vector((cos(a) * 2, sin(a) * 2, z * 3))); return r, z
    o = aylanma(P, m, 144, 110, sh=sh); o.scale = (1, .66, 1); o.rotation_euler.y = -.13
    q = Matrix.Rotation(-.13, 3, 'Y'); ip = arqon_m('#d9b878', '#94683a'); ti = mat('#e3c48c', '#a77c45', .7, ao=.6, aod=.04)
    # chok va tikuv
    for i in range(15):
        t = .10 + i * .052; c = egri([(r, 0, z) for r, z in P], .12 + i * .036); r = c.x * 1.015; a0 = -1.75
        A, B_ = [q @ Vector((r * cos(a0 + d), r * sin(a0 + d) * .66, c.z + e)) for d, e in ((-.085, .012), (.085, -.012))]; arqon([A, A.lerp(B_, .5) + Vector((0, -.016, 0)), B_], .0105, ti, 1)
    for z, r in ((.955, .118), (.995, .112)): arqon([q @ Vector((r * cos(a), r * sin(a) * .72, z)) for a in [i / 20 * 2 * pi for i in range(20)]], .024, ip, yopiq=True)
    tq = mat('#7a4a22', '#4b2a10', .6, cho=(12, 12, 1), qirra=.4); o = aylanma([(0, 1.05), (.075, 1.06), (.08, 1.16), (.095, 1.18), (.09, 1.25), (.0, 1.26)], tq, 32, 24); o.rotation_euler.y = -.13; o.scale = (1, .85, 1)
    arqon([q @ Vector(v) for v in ((.09, .0, .97), (.30, .02, 1.02), (.52, .03, .86), (.62, .04, .58), (.60, .04, .32), (.47, .03, .15), (.33, .0, .09))], .03, arqon_m('#6b3a1a', '#3d1d0a'))
    # tomchi
    g = Tugun('tomchi'); lw = g.n('LayerWeight', Blend=.4).outputs[1]; z = g.n('SeparateXYZ', i0=g.n('TexCoord').outputs['Generated']).outputs[2]
    c = g.mix(z, lin('#6fd6ff'), lin('#0b5fc4')); c = g.mix(lw, c, lin('#04338c')); p = g.n('BsdfPrincipled', Base_Color=c, Roughness=.05); p.inputs['Coat Weight'].default_value = 1
    g.t.links.new(g.mix(lw, lin('#1c86e0'), (0, 0, 0, 1)), p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .35; g.n('OutputMaterial', Surface=p.outputs[0])
    aylanma([(0, 0), (.10, .012), (.165, .08), (.18, .17), (.145, .28), (.08, .39), (.03, .48), (0, .53)], g.m, 48, 48).location = (-.40, -.46, .02)
    chiz('suv')


def yem():
    yangi(az=-8, el=38); rg = np.random.default_rng(4); n = 6500; q = 9; t = np.linspace(-1, 1, q)
    rr, a = np.sqrt(rg.random(n)), rg.random(n) * 2 * pi; ln = rg.uniform(.72, 1.05, (n, 1)); T = t[None] * ln
    en = .15 + .34 * np.abs(T) ** 1.4; X = np.zeros((n, q, 3)); w = rg.normal(0, 1, (n, 1)); w2 = rg.normal(0, 1, (n, 1))
    X[..., 0] = T * .78; X[..., 1] = (rr * np.cos(a))[:, None] * en + w * .05 * T ** 2; X[..., 2] = (rr * np.sin(a))[:, None] * en * .8 + w2 * .05 * T ** 2 - .10 * T ** 2
    R = np.array(Matrix.Rotation(.62, 3, 'Z')); X = X @ R.T
    tola_x(X, .0075, somon_m(.55), ['#8f9f38', '#b9b04e', '#d9c46c', '#6d8a2c', '#e6d488', '#a3a844'], 1, .7)
    # beda barglari va binafsha gullar
    b = [tor(lambda u, v: Vector(((u - .5) * .55 * sin(pi * min(1, v * .85 + .1)) ** .8, v, .12 * (abs(u - .5) * 2) ** 1.5 + .1 * v * v)), 6, 8, mat(c, d, .5, ao=.55, aod=.06, var=.2, scale=9)) for c, d in (('#5f8a24', '#3f6416'), ('#86a838', '#567920'), ('#a8b04a', '#7c8a2c'))]
    gu = mat('#8a4fc0', '#5e2b93', .6, ao=.5, aod=.05)
    g_ = shar(1, (0, 0, -9), (.62, .62, 1), m=gu, seg=20, sh=lambda p: p * (1 + .35 * abs(noise.noise(p * 4)))); g_.hide_render = True
    for o in b: o.hide_render = True
    rn = random.Random(3)
    for i in range(900):
        k = rn.randrange(n); u = rn.choice((0, 0, 0, 1, q - 2, q - 1, q - 1, q - 1)); p = Vector(X[k, u]); d = (Vector(X[k, u]) - Vector(X[k, 4])).normalized()
        if rr[k] < .45: continue
        for j in (-1, 0, 1):
            v = (d + Vector((rn.gauss(0, .5), rn.gauss(-.25, .5), rn.gauss(.1, .5))) + d.orthogonal() * j * .8).normalized(); nusxa(rn.choice(b), p, v.to_track_quat('Y', 'Z').to_euler(), rn.uniform(.075, .12))
    for i in range(60):
        k = rn.randrange(n); u = rn.choice((0, q - 1, q - 1)); p = Vector(X[k, u])
        if rr[k] < .5: continue
        nusxa(g_, p + Vector((0, -.03, .02)), (rn.uniform(-.6, .6), rn.uniform(-.6, .6), 0), rn.uniform(.045, .065))
    ar = arqon_m(); Rm = Matrix(R.tolist())
    for x in (-.045, .03, .1): arqon([Rm @ Vector((x + .01 * sin(a), .178 * cos(a), .178 * sin(a))) for a in [i / 24 * 2 * pi for i in range(24)]], .028, ar, yopiq=True)
    for e in ((-.12, -.42), (.12, -.40)): arqon([Rm @ Vector((.03, -.17, .03)), Rm @ Vector((.03, -.25, 0)) + Vector((e[0] * .4, 0, -.03)), Rm @ Vector((.03, -.24, 0)) + Vector((e[0], 0, e[1] * .55))], .02, ar)
    chiz('yem')


HAMMASI = [tuz, qogoz, gilam, moyna, ipak, don, meva, sopol, chinni, ziravor, paxta, suv, yem]
