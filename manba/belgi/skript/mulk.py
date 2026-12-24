# Mulk belgilari: ustaxona, kamon, sovut, po'lat, atlas
from umumiy import *
from amallar import metall, yogoch, tigh, dasta, guruh
from mollar import arqon_m


def ustaxona():
    """Sandon to'nka ustida, bolg'a va qizigan tig'."""
    yangi(az=-30, el=20); y = yogoch('#8a5a30', '#4a2a12'); te = metall('#6b7078', '#2c3036', .38, var=.35); po = metall('#b8c0c8', '#6e767e', .3)
    aylanma([(0, 0), (.40, 0), (.43, .04), (.40, .20), (.385, .40), (.40, .50), (.39, .53), (0, .53)], y, 60, 50, sh=lambda a, t, r, z: (r * (1 + .025 * sin(a * 5) + .015 * sin(a * 11 + 1)), z))
    for z in (.10, .42): aylanma([(.415, z), (.44, z), (.44, z + .06), (.415, z + .06)], te, 60, 12)
    quti((.24, .15, .05), te, .15, 4, loc=(0, 0, .58)); quti((.13, .09, .08), te, .1, 4, loc=(0, 0, .69)); quti((.33, .13, .085), te, .10, 4, loc=(-.02, 0, .84))
    tor(lambda u, v: Vector((.30 + v * .36, cos(u * 2 * pi) * .115 * (1 - v) ** .7, .865 + sin(u * 2 * pi) * .062 * (1 - v) ** .7 + .02 * v)), 28, 40, te, True)
    # qizigan tig'
    q = tigh(nur('#ff7a1e', 2.4), .62, .10, -.10, qal=.03); q.rotation_euler = (pi / 2, 0, -pi / 2 - .35); q.location = (.26, .06, .955)
    # bolg'a
    L = [quti((.15, .062, .062), po, .12, 4, loc=(0, 0, .62)), aylanma([(0, 0), (.032, 0), (.036, .1), (.026, .3), (.030, .62), (0, .68)], y, 24, 40)]
    guruh(L, (-.34, -.42, .30), Matrix.Rotation(.36, 3, 'Y') @ Matrix.Rotation(.42, 3, 'X')); chiz('ustaxona')


def kamon():
    yangi(az=0, el=4, soya=False, uzoq=9); y = yogoch('#9c5a26', '#54270e', cho=(12, 12, 1.5), coat=.6); ch = mat('#7d1c16', '#3c0a08', .5, ao=.5, aod=.05, qirra=.4, coat=.3); jz = metall('#e6b04c', '#9c6218', .25); ip = mat('#efe3c4', '#b89f6e', .7)
    P = [(.34, 0, .92), (.16, 0, .80), (-.10, 0, .58), (-.26, 0, .30), (-.20, 0, .06), (-.20, 0, -.06), (-.26, 0, -.30), (-.10, 0, -.58), (.16, 0, -.80), (.34, 0, -.92)]
    def f(u, v):
        p = egri(P, v); k = abs(v - .5) * 2; w = .062 * (1 - .55 * k ** 2) + .012 * math.exp(-(k / .12) ** 2); return p + Vector((cos(u * 2 * pi) * w, sin(u * 2 * pi) * w * .62, 0))
    L = [tor(f, 24, 160, y, True), tor(lambda u, v: f(u, .44 + .12 * v) + (f(u, .44 + .12 * v) - egri(P, .44 + .12 * v)) * .22, 24, 40, ch, True)]
    for t in (.14, .30, .70, .86): L.append(tor(lambda u, v, t=t: f(u, t + .02 * v) + (f(u, t + .02 * v) - egri(P, t + .02 * v)) * .16, 24, 8, jz, True))
    L.append(arqon([(.33, 0, .90), (.20, 0, 0), (.33, 0, -.90)], .011, ip, 2))
    guruh(L, (-.22, .05, .02), Matrix.Rotation(.30, 3, 'Y'))
    # sadoq va o'qlar
    qz = mat('#24507e', '#10263f', .5, var=.3, scale=6, ao=.6, aod=.08, bump=.3, bscale=50, coat=.3); po = metall('#dfe6ec', '#9aa4ae', .3); tuk_ = mat('#f0ece0', '#b9ad92', .8); tukq = mat('#c22a1c', '#7a120a', .8)
    S = [tor(lambda u, v: Vector((cos(u * 2 * pi) * (.125 + .045 * v), sin(u * 2 * pi) * .085, v * .86)), 40, 60, qz, True)]
    for z in (0, .40, .80): S.append(tor(lambda u, v, z=z: Vector((cos(u * 2 * pi) * (.132 + .045 * (z + .06 * v) / .86) * 1.05, sin(u * 2 * pi) * .094, z + .06 * v)), 40, 6, jz, True))
    rn = random.Random(3)
    for i in range(6):
        x, yy = -.10 + i * .042, (.03 if i % 2 else -.02); h = 1.16 + rn.uniform(-.05, .06)
        S.append(aylanma([(0, .5), (.011, .5), (.011, h), (0, h + .01)], y, 12, 10)); S[-1].location = (x, yy, 0)
        for a in (0, 2.1, 4.2):
            S.append(tor(lambda u, v, a=a, x=x, yy=yy, h=h: Vector((x + cos(a) * (.011 + u * .038 * sin(pi * min(1, v * 1.2 + .1))), yy + sin(a) * (.011 + u * .038 * sin(pi * min(1, v * 1.2 + .1))), h - .22 + .20 * v)), 4, 12, tukq if i % 3 == 0 else tuk_))
    guruh(S, (.30, -.16, -.86), Matrix.Rotation(.34, 3, 'Y')); chiz('kamon')


def sovut():
    yangi(az=-16, el=10); po = metall('#cfd6dd', '#8b949d', .28, var=.2); jz = metall('#e6b04c', '#9c6218', .25); qz = mat('#8f1a16', '#4c0807', .5, ao=.5, aod=.06, coat=.3)
    # qalqon, orqada
    L = [aylanma([(0, .12), (.10, .115), (.30, .085), (.50, .03), (.56, 0), (.545, -.02), (.40, .03), (.2, .07), (0, .09)], qz, 90, 70)]
    for r, z in ((.16, .108), (.36, .066), (.545, .005)): L.append(aylanma([(r - .022, z), (r - .015, z + .022), (r + .015, z + .018), (r + .022, z - .008)], jz, 90, 12))
    L.append(aylanma([(0, .20), (.05, .19), (.10, .15), (.125, .115), (.11, .10)], jz, 48, 30))
    for i in range(12): a = i * pi / 6; L.append(shar(.022, (cos(a) * .26, sin(a) * .26, .10), m=jz, seg=14))
    for i in range(18): a = i * pi / 9; L.append(shar(.020, (cos(a) * .455, sin(a) * .455, .05), m=jz, seg=14))
    guruh(L, (.30, .30, .60), Matrix.Rotation(pi / 2 - .12, 3, 'X') @ Matrix.Rotation(.0, 3, 'Y'))
    # dubulg'a
    D = [aylanma([(.335, .0), (.345, .03), (.338, .16), (.30, .32), (.21, .47), (.10, .575), (.045, .63), (.028, .70), (.018, .80), (0, .86)], po, 90, 90, sh=lambda a, t, r, z: (r * (1 + .012 * cos(a * 14) * (1 - t)), z))]
    D.append(aylanma([(.335, -.01), (.362, .0), (.362, .075), (.338, .085)], jz, 90, 20)); D.append(aylanma([(.05, .60), (.062, .62), (.048, .65), (.03, .66)], jz, 40, 14))
    D.append(tor(lambda u, v: Vector(((u - .5) * .055, -.37 - .012 * sin(u * pi), .06 - v * .24)), 6, 16, jz, qalin=.014))
    zr = mat('#aab3bb', '#4d565f', .4, metal=1, var=.3, scale=30, bump=1.2, bscale=110, ao=.7, aod=.05)
    D.append(tor(lambda u, v: (lambda a: Vector((cos(a) * (.345 + .05 * v), sin(a) * (.345 + .05 * v), .0 - v * (.34 + .03 * sin(a * 7)))))(-pi / 2 + .5 + u * (2 * pi - 1.0)), 90, 40, zr, qalin=.012))
    guruh(D, (-.20, -.14, .36), Matrix.Rotation(-.05, 3, 'Y')); chiz('sovut')


def polat():
    """Po'lat quymalari va bitta tayyor tig'."""
    yangi(az=-34, el=28); po = metall('#9fa9b3', '#4a535c', .32, var=.35, scale=5); och = metall('#e4ebf1', '#a9b4be', .26); jz = metall('#e6b04c', '#9c6218', .25); ch = mat('#3b1a10', '#1d0a05', .5, coat=.3); rn = random.Random(5)
    def quyma(loc, rz):
        o = quti((.36, .105, .062), po, .06, 5, 0, lambda c, n: Vector((c.x * (1 - .10 * (c.z > 0)), c.y * (1 - .28 * (c.z > 0)), c.z)) + n * .006 * noise.noise(c * 14)); o.location = loc; o.rotation_euler.z = rz + rn.uniform(-.03, .03)
    for i in range(3): quyma((0, -.24 + i * .24, .065), 0)
    for i in range(2): quyma((-.12 + i * .24, .0, .19), pi / 2)
    quyma((0, .0, .315), 0)
    L = [tigh(och, .95, .115, -.10)] + dasta(jz, ch, .72); guruh(L, (.34, -.30, .425), Matrix.Rotation(-pi / 2 - .13, 3, 'Y') @ Matrix.Rotation(pi / 2 - .3, 3, 'Z')); chiz('polat')


def atlas_rasm(w=768, h=768):
    """Xonatlas: abrband, chetlari sochilgan uzun gullar."""
    g = np.random.default_rng(4); x, y = np.meshgrid(np.arange(w) / w, np.arange(h) / h)
    s = g.random(w); s = (s - .5) * .055  # har ip o'zicha siljigan
    Y = y + s[(x * w).astype(int)] + .012 * np.sin(x * 40)
    rang = [np.array(lin(c)[:3]) ** (1 / 2.2) for c in ('#b3121d', '#f2c230', '#f6efe0', '#1d7a4c', '#1b1a1e', '#5a1a78')]
    im = np.zeros((h, w, 3)) + rang[0]
    for k, (c0, eni, bal, sil) in enumerate(((1, .40, .40, 0), (4, .30, .32, 0), (2, .20, .24, 0), (3, .10, .15, 0), (1, .22, .16, .5), (5, .14, .10, .5), (2, .06, .05, .5))):
        u = (x * 3 + .5 * 0) % 1 - .5; v = ((Y * 2 + sil) % 1) - .5
        im[(np.abs(u) / eni * 1.6 + np.abs(v) / bal * 1.0) < 1 - .22 * np.cos(v / bal * 5)] = rang[c0]
    return im.astype(np.float32)


def atlas():
    yangi(az=-30, el=30); m = mat(img=rasm(atlas_rasm()), rough=.30, var=.10, scale=6, sheen=.5, ao=.6, aod=.12, coat=.35)
    rn = random.Random(2)
    for i in range(4):  # taxlangan to'plar
        z = .075 + i * .135; o = quti((.52 - .02 * i, .36 - .015 * i, .072), m, .16, 5, .06, lambda c, n, i=i: c + n * .012 * noise.noise(c * 4 + Vector((i, 0, 0)))); o.location = (rn.uniform(-.02, .02), rn.uniform(-.02, .02), z); o.rotation_euler.z = rn.uniform(-.06, .06)
        for l in o.data.uv_layers[0].data: l.uv = (l.uv[0] * .75 + .5 + i * .13, l.uv[1] * 1.0 + .5 + i * .2)
    # tepadan osilib tushgan uchi
    def f(u, v):
        X = -.26 + .52 * u; t = v * 1.35; w = .02 * sin(u * 11 + 1) * v
        if t < .42: return Vector((X, .30 - t * 1.62, .565 + .012 * sin(u * 9 + t * 9)))
        k = t - .42; return Vector((X * (1 + .10 * k), -.395 - .035 * math.sin(min(1, k * 4) * pi / 2) - .03 * sin(u * 13) * k, .555 - k * .60 + w))
    o = tor(f, 60, 90, m, qalin=.012); L = o.data.uv_layers[0].data
    for l in L: l.uv = (l.uv[0] * .55 + .1, l.uv[1] * 1.1)
    chiz('atlas')


HAMMASI = [ustaxona, kamon, sovut, polat, atlas]
