# Umumiy asbob: shakl, material, yoritish, kamera. Har belgi sahnasi shundan foydalanadi.
import bpy, bmesh, math, random, os, time
import numpy as np
from mathutils import Vector, Matrix, noise
from math import pi, sin, cos, sqrt

XOM = '/tmp/belgi'
K = dict(az=-28, el=26, soya=True, byust=False, px=384, spp=48, kuch=1.0, tor=None)
SOZ = {}


def yangi(**k):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    SOZ.clear(); SOZ.update(K); SOZ.update(k)
    random.seed(7)


def lin(h, a=1):
    if not isinstance(h, str):
        return tuple(h[:3]) + (a,)
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (a,)


# ---------- material ----------
class Tugun:
    def __init__(s, nom):
        s.m = bpy.data.materials.new(nom)
        s.m.use_nodes = True
        s.t = s.m.node_tree
        s.t.nodes.clear()

    def n(s, tur, at=None, **kir):
        d = s.t.nodes.new('ShaderNode' + tur)
        for k, v in (at or {}).items():
            setattr(d, k, v)
        for k, v in kir.items():
            sk = d.inputs[int(k[1:])] if k[0] == 'i' and k[1:].isdigit() else d.inputs[k.replace('_', ' ')]
            if isinstance(v, bpy.types.NodeSocket):
                s.t.links.new(v, sk)
            else:
                sk.default_value = v
        return d

    def mix(s, f, a, b, tur='MIX'):
        d = s.t.nodes.new('ShaderNodeMix')
        d.data_type = 'RGBA'; d.blend_type = tur
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket):
                s.t.links.new(v, d.inputs[i])
            else:
                d.inputs[i].default_value = v
        return d.outputs[2]

    def ma(s, op, a, b=0.0, c=0.0):
        return s.n('Math', {'operation': op}, i0=a, i1=b, i2=c).outputs[0]

    def ramp(s, f, a, b):
        return s.n('MapRange', {'interpolation_type': 'SMOOTHSTEP'}, i0=f, i1=a, i2=b).outputs[0]


def mat(rang='#888888', ikki=None, rough=.6, metal=0, var=.35, scale=4, bump=0., bscale=30, ao=.65, aod=.25, qirra=0.,
        sheen=0, coat=0, sss=0, aniso=0, trans=0, img=None, proj='UV', toq=0, tw=(60, 60), attr=None, ior=1.5, chuq=0,
        cho=None):
    """rang — asosiy, ikki — dog' rangi, ao — burchak qorayishi, qirra — qirrasi ochroq, toq — mato to'qimasi (bump),
    img — naqsh rasmi, chuq — img yorqinligidan bo'rtma, cho — yog'och tolasi yo'nalishi (x,y,z masshtab)."""
    g = Tugun('m')
    tc = g.n('TexCoord')
    ob = tc.outputs['Object']
    if cho:
        ob = g.n('Mapping', i0=ob, Scale=cho).outputs[0]
    nz = g.n('TexNoise', Vector=ob, Scale=scale, Detail=6., Roughness=.62)
    shov = g.ramp(nz.outputs[0], .34, .66)
    tx = None
    if img is not None:
        tx = g.n('TexImage', {'image': img, 'interpolation': 'Cubic'}, Vector=tc.outputs[proj])
        rg = tx.outputs[0]
    elif attr:
        rg = g.n('Attribute', {'attribute_name': attr}).outputs[0]
    else:
        rg = lin(rang)
    if ikki:
        rg = g.mix(shov, rg, lin(ikki))
    if var:
        v = g.n('MapRange', i0=nz.outputs[0], i1=.3, i2=.7, i3=1 - var, i4=1 + var * .45).outputs[0]
        rg = g.mix(1., rg, g.n('CombineColor', i0=v, i1=v, i2=v).outputs[0], 'MULTIPLY')
    if qirra:
        p = g.ramp(g.n('NewGeometry').outputs['Pointiness'], .505, .58)
        rg = g.mix(g.ma('MULTIPLY', p, qirra), rg, g.mix(.55, rg, (1, .93, .8, 1)))
    if ao:
        a = g.n('AmbientOcclusion', {'samples': 4}, Distance=aod).outputs['AO']
        a = g.n('MapRange', i0=a, i1=.05, i2=.85, i3=1 - ao, i4=1.).outputs[0]
        # soyasi qora emas, iliq jigarrang
        rg = g.mix(1., rg, g.mix(a, (.30 * (1 - ao) + .10, .16 * (1 - ao) + .05, .10 * (1 - ao) + .04, 1), (1, 1, 1, 1)), 'MULTIPLY')
    b = g.n('BsdfPrincipled', Base_Color=rg, Roughness=rough, Metallic=metal, IOR=ior)
    for k, v in (('Sheen Weight', sheen), ('Coat Weight', coat), ('Subsurface Weight', sss), ('Anisotropic', aniso),
                 ('Transmission Weight', trans)):
        b.inputs[k].default_value = v
    if sheen:
        b.inputs['Sheen Roughness'].default_value = .35
    if coat:
        b.inputs['Coat Roughness'].default_value = .06
    if sss:
        b.inputs['Subsurface Radius'].default_value = (.12, .09, .07)
    if aniso:
        g.t.links.new(g.n('Tangent', {'direction_type': 'UV_MAP'}).outputs[0], b.inputs['Tangent'])
    nor = None
    if toq:
        uv = g.n('SeparateXYZ', i0=tc.outputs['UV'])
        u = g.ma('SINE', g.ma('MULTIPLY', uv.outputs[0], tw[0] * 2 * pi))
        w = g.ma('SINE', g.ma('MULTIPLY', uv.outputs[1], tw[1] * 2 * pi))
        nor = g.n('Bump', Strength=toq, Distance=.012, Height=g.ma('MULTIPLY', u, w)).outputs[0]
    if chuq and tx:
        kw = dict(Strength=1., Distance=chuq, Height=tx.outputs[0])
        if nor: kw['Normal'] = nor
        nor = g.n('Bump', **kw).outputs[0]
    if bump:
        nb = g.n('TexNoise', Vector=ob, Scale=bscale, Detail=5., Roughness=.6)
        kw = dict(Strength=bump, Distance=.03, Height=nb.outputs[0])
        if nor: kw['Normal'] = nor
        nor = g.n('Bump', **kw).outputs[0]
    if nor:
        g.t.links.new(nor, b.inputs['Normal'])
        if coat: g.t.links.new(nor, b.inputs['Coat Normal'])
    g.n('OutputMaterial', Surface=b.outputs[0])
    return g.m


def shisha(rang='#e8f4f2', kuch=.16):
    """Shaffof fonda ham ishlaydigan shisha: tiniq + yaltirash."""
    g = Tugun('shisha')
    f = g.n('Fresnel', IOR=1.45).outputs[0]
    gl = g.n('BsdfGlossy', Color=(1, 1, 1, 1), Roughness=.04).outputs[0]
    lw = g.n('LayerWeight', Blend=.35).outputs[1]
    df = g.n('BsdfDiffuse', Color=lin('#7fa9a8')).outputs[0]
    tr = g.n('BsdfTransparent', Color=lin(rang)).outputs[0]
    a = g.n('MixShader', i0=g.ma('MULTIPLY_ADD', lw, .55, kuch * .4), i1=tr, i2=df).outputs[0]
    s = g.n('MixShader', i0=g.ma('MULTIPLY_ADD', f, 1.3, .04), i1=a, i2=gl).outputs[0]
    g.n('OutputMaterial', Surface=s)
    return g.m


def nur(rang, kuch=1.):
    g = Tugun('nur')
    g.n('OutputMaterial', Surface=g.n('Emission', Color=lin(rang), Strength=kuch).outputs[0])
    return g.m


def rasm(a, nom='naqsh'):
    """numpy (h,w,3) sRGB 0..1 -> Blender rasmi (birinchi qator pastda)."""
    h, w = a.shape[:2]
    i = bpy.data.images.new(nom, w, h)
    b = np.ones((h, w, 4), np.float32); b[..., :3] = np.clip(a, 0, 1)
    i.pixels.foreach_set(b.ravel()); i.update(); i.pack()
    return i


# ---------- shakl ----------
def obyekt(v, f, m=None, uv=None, silliq=True, nom='o'):
    me = bpy.data.meshes.new(nom)
    me.from_pydata([tuple(x) for x in v], [], f)
    if uv is not None:
        l = me.uv_layers.new(name='UV')
        l.data.foreach_set('uv', np.asarray(uv, np.float32).ravel())
    if silliq:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    me.update()
    return o


def tor(fn, nu, nv, m=None, yopiq=False, qalin=0, uvk=(1, 1), nom='tor', off=-1):
    """fn(u,v)->nuqta; u bo'yicha nu, v bo'yicha nv katak. yopiq — u aylana."""
    V, F, U = [], [], []
    mu = nu if yopiq else nu + 1
    for j in range(nv + 1):
        for i in range(mu):
            V.append(fn(i / nu, j / nv))
    for j in range(nv):
        for i in range(nu):
            a, b = j * mu + i, j * mu + (i + 1) % mu
            F.append((a, b, b + mu, a + mu))
            for x, y in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                U.append((x / nu * uvk[0], y / nv * uvk[1]))
    o = obyekt(V, F, m, U, nom=nom)
    if qalin:
        s = o.modifiers.new('q', 'SOLIDIFY'); s.thickness = qalin; s.offset = off
    return o


def egri(p, t):
    """Catmull-Rom: nuqtalar ro'yxati bo'ylab t 0..1."""
    n = len(p) - 1
    x = min(max(t, 0), 1) * n
    i = min(int(x), n - 1); f = x - i
    a, b, c, d = (Vector(p[max(0, min(n, i + k))]) for k in (-1, 0, 1, 2))
    return ((b * 2) + (c - a) * f + (a * 2 - b * 5 + c * 4 - d) * f * f + (b * 3 - a - c * 3 + d) * f ** 3) * .5


def aylanma(prof, m=None, seg=72, npr=60, qalin=0, uvk=(1, 1), sh=None, nom='aylanma'):
    """prof: (r,z) nuqtalar, silliq egri. sh(theta,t,r,z)->(r,z) shaklni buzish."""
    P = [(r, 0, z) for r, z in prof]
    def f(u, v):
        q = egri(P, v); r, z = max(q.x, .0005), q.z; a = u * 2 * pi
        if sh: r, z = sh(a, v, r, z)
        return Vector((r * cos(a), r * sin(a), z))
    return tor(f, seg, npr, m, True, qalin, uvk, nom)


def arqon(pts, r=.03, m=None, tola=3, bur=None, n=None, yopiq=False):
    """Eshilgan arqon: yo'l bo'ylab burama tolalar."""
    P = [Vector(p) for p in pts]
    if yopiq: P = P + [P[0]]
    uz = sum((P[i + 1] - P[i]).length for i in range(len(P) - 1))
    n = n or max(24, int(uz / (r * .55)))
    yol = [egri(P, i / n) for i in range(n + 1)]
    ram = []; nn = None
    for i in range(n + 1):
        t = (yol[min(i + 1, n)] - yol[max(i - 1, 0)]).normalized()
        if nn is None:
            nn = t.orthogonal().normalized()
        nn = (nn - t * nn.dot(t)).normalized()
        ram.append((nn.copy(), t.cross(nn)))
    bur = bur or uz / (r * 7)
    if yopiq: bur = round(bur)
    cu = bpy.data.curves.new('arqon', 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = r * (.56 if tola > 1 else 1); cu.bevel_resolution = 3
    for k in range(tola):
        s = cu.splines.new('POLY'); s.points.add(n)
        for i, p in enumerate(yol):
            a = 2 * pi * (k / tola + bur * i / n); q = p
            if tola > 1: q = p + (ram[i][0] * cos(a) + ram[i][1] * sin(a)) * r * .52
            s.points[i].co = (*q, 1)
        s.use_smooth = True
    o = bpy.data.objects.new('arqon', cu)
    bpy.context.scene.collection.objects.link(o)
    if m: cu.materials.append(m)
    cu.use_fill_caps = True
    return o


def tosh(o_, m=None, seed=0, n=16, bev=.05, sub=2, disp=.03, dsc=3, s=(1, 1, 1)):
    """Qirrali tosh: tasodifiy nuqtalar qobig'i, qirrasi pahlangan."""
    rn = random.Random(seed)
    bm = bmesh.new()
    for _ in range(n):
        v = Vector([rn.uniform(-1, 1) for _ in range(3)])
        k = max(abs(c) for c in v); v = v / k * rn.uniform(.82, 1)
        bm.verts.new((v.x * s[0], v.y * s[1], v.z * s[2]))
    r = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[g for g in r['geom_interior'] if isinstance(g, bmesh.types.BMVert)], context='VERTS')
    bmesh.ops.dissolve_limit(bm, angle_limit=.22, verts=bm.verts, edges=bm.edges)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=2, affect='EDGES', profile=.6, clamp_overlap=True)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=sub, use_grid_fill=True)
    bm.normal_update()
    of = Vector((seed * 3.1, seed * 1.7, 0))
    for v in list(bm.verts):
        v.co += v.normal * noise.fractal(v.co * dsc + of, .6, 2, 4) * disp
    me = bpy.data.meshes.new('tosh'); bm.to_mesh(me); bm.free()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new('tosh', me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    o.location = o_
    o.rotation_euler = [rn.uniform(-.4, .4), rn.uniform(-.4, .4), rn.uniform(0, 6)]
    return o


def quti(s, m=None, dum=.0, sub=5, shish=0., sh=None, loc=(0, 0, 0), rot=(0, 0, 0), bev=.03):
    """Yumshoq quti: s — yarim o'lcham, dum — burchak yumaloqligi 0..1, shish — o'rtasi bo'rtgan."""
    n = 2 ** sub
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=n - 1, use_grid_fill=True)
    uv = bm.loops.layers.uv.new('UV')
    for f in bm.faces:
        k = max(range(3), key=lambda i: abs(f.normal[i])); a, b = [i for i in range(3) if i != k]
        for l in f.loops: l[uv].uv = (l.vert.co[a] * s[a], l.vert.co[b] * s[b])
    for v in bm.verts:
        c = v.co.copy(); x, y, z = c
        sf = Vector((x * sqrt(1 - y * y / 2 - z * z / 2 + y * y * z * z / 3), y * sqrt(1 - z * z / 2 - x * x / 2 + z * z * x * x / 3),
                     z * sqrt(1 - x * x / 2 - y * y / 2 + x * x * y * y / 3)))
        q = c.lerp(sf, dum)
        w = shish
        q = Vector((q.x * (1 + w * (1 - y * y) * (1 - z * z)), q.y * (1 + w * (1 - x * x) * (1 - z * z)), q.z * (1 + w * (1 - x * x) * (1 - y * y))))
        v.co = Vector((q.x * s[0], q.y * s[1], q.z * s[2]))
    bm.normal_update()
    if sh:
        yb = [sh(v.co.copy(), v.normal.copy()) for v in bm.verts]
        for v, q in zip(bm.verts, yb): v.co = q
    me = bpy.data.meshes.new('quti'); bm.to_mesh(me); bm.free()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new('quti', me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    o.location = loc; o.rotation_euler = rot
    return o


def shar(r, loc=(0, 0, 0), s=(1, 1, 1), rot=(0, 0, 0), m=None, seg=24, sh=None):
    f = lambda u, v: (lambda p: sh(p) if sh else p)(Vector((sin(pi * v) * cos(2 * pi * u) * s[0], sin(pi * v) * sin(2 * pi * u) * s[1], -cos(pi * v) * s[2])) * r)
    o = tor(f, seg, seg // 2, m, True, nom='shar')
    o.location = loc; o.rotation_euler = rot
    return o


def nusxa(o, loc, rot=(0, 0, 0), s=1., m=None):
    n = bpy.data.objects.new('n', o.data); bpy.context.scene.collection.objects.link(n)
    n.location = loc; n.rotation_euler = rot; n.scale = (s,) * 3 if not hasattr(s, '__len__') else s
    if m:
        n.material_slots[0].link = 'OBJECT'; n.material_slots[0].material = m
    return n


def qop(R=.5, H=.75, m=None, seed=1, og=.8, rol=.055, burma=.03, loc=(0, 0, 0), s=1., ich=.12):
    """Og'zi ochiq, cheti qaytarilgan qop. og — og'iz radiusi (R ulushi)."""
    pr = [(.02, .015), (R * .7, 0), (R * .97, .06 * H), (R * 1.06, .32 * H), (R * .98, .62 * H), (R * og, .88 * H), (R * og, .97 * H),
          (R * og + rol, 1.0 * H + rol * .2), (R * og + rol * 1.9, .97 * H - rol * .3), (R * og + rol * 1.9, .93 * H - rol * 1.3),
          (R * og + rol * .9, .93 * H - rol), (R * og + rol * .55, .97 * H), (R * og - rol * .2, 1.0 * H), (R * og - rol * .4, .9 * H), (R * og - rol * .8, (1 - ich * 2) * H)]
    def sh(a, t, r, z):
        d = Vector((cos(a), sin(a), 0))
        w = .35 + .9 * min(z / H, 1)
        r += burma * w * noise.noise(Vector((cos(a) * 4.2, sin(a) * 4.2, z * 1.6 + seed * 5)))
        r += burma * .6 * w * noise.noise(Vector((cos(a) * 9, sin(a) * 9, z * 2.2 + seed * 9)))
        r += burma * 1.1 * noise.noise(Vector((cos(a) * 1.3, sin(a) * 1.3, z * 2 + seed)))
        z += burma * 1.1 * min(z / H, 1) * noise.noise(Vector((cos(a) * 1.8, sin(a) * 1.8, seed * 3)))
        return r, max(z, 0)
    o = aylanma(pr, m, 120, 110, uvk=(1, 1), sh=sh, nom='qop')
    o.location = loc; o.scale = (s,) * 3
    return o


def tuk(o, n, uz, r, m, egil=.6, yon=(0, 0, -1), sepil=.25, ranglar=None, seed=0, qism=5, filt=None, burma=0, yoy=None):
    """Sirtdan o'sgan tuk/tola. egil — yon tomonga yotish. ranglar — har tolaga tasodifiy rang ('rang' atributi)."""
    rg = np.random.default_rng(seed)
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles()
    mw = np.array(o.matrix_world)
    V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
    T = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3)
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    nr = np.cross(B - A, C - A); ar = np.linalg.norm(nr, axis=1)
    i = rg.choice(len(T), n, p=ar / ar.sum())
    u, v = rg.random(n), rg.random(n); q = u + v > 1; u[q] = 1 - u[q]; v[q] = 1 - v[q]
    P = A[i] + (B - A)[i] * u[:, None] + (C - A)[i] * v[:, None]
    N = nr[i] / np.maximum(ar[i], 1e-9)[:, None]
    o.evaluated_get(dg).to_mesh_clear()
    if filt is not None:
        k = filt(P, N); P, N = P[k], N[k]; n = len(P)
    return tola(P, N, uz * rg.uniform(.6, 1.15, n), r, m, egil, yon if not yoy else yoy(P, N), sepil, ranglar, seed, qism, burma)


def tola(P, N, uz, r, m, egil=.5, yon=(0, 0, -1), sepil=.2, ranglar=None, seed=0, qism=5, burma=0, uchi=.15):
    """P nuqtadan N tomonga uz uzunlikdagi tolalar."""
    rg = np.random.default_rng(seed + 1); n = len(P)
    P = np.asarray(P, float); N = np.asarray(N, float)
    d = N + rg.normal(0, sepil, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
    y = np.broadcast_to(np.asarray(yon, float), (n, 3))
    uz = np.broadcast_to(np.asarray(uz, float), (n,))
    X = np.zeros((n, qism, 3)); X[:, 0] = P; w = rg.normal(0, 1, (n, 3))
    for k in range(1, qism):
        t = k / (qism - 1)
        dd = d + y * egil * t * 1.6 + w * burma * sin(t * 6)
        dd /= np.linalg.norm(dd, axis=1)[:, None]
        X[:, k] = X[:, k - 1] + dd * (uz / (qism - 1))[:, None]
    return tola_x(X, r, m, ranglar, seed, uchi)


def tola_x(X, r, m, ranglar=None, seed=0, uchi=.15):
    """X (n, qism, 3) — tayyor tola nuqtalari."""
    X = np.asarray(X); n, qism = X.shape[:2]; rg = np.random.default_rng(seed + 2)
    c = bpy.data.hair_curves.new('tuk'); c.add_curves([qism] * n)
    c.attributes['position'].data.foreach_set('vector', X.astype(np.float32).ravel())
    ra = c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT')
    k = np.linspace(1, uchi, qism)
    ra.data.foreach_set('value', (np.tile(k, (n, 1)) * r * rg.uniform(.7, 1.2, (n, 1))).astype(np.float32).ravel())
    if ranglar:
        L = np.array([lin(x) for x in ranglar]); a = rg.integers(0, len(L), n); b = rg.integers(0, len(L), n); f = rg.random((n, 1))
        cc = c.attributes.new('rang', 'FLOAT_COLOR', 'CURVE')
        cc.data.foreach_set('color', (L[a] * f + L[b] * (1 - f)).astype(np.float32).ravel())
    o = bpy.data.objects.new('tuk', c); bpy.context.scene.collection.objects.link(o)
    c.materials.append(m)
    return o


def soch_m(rough=.35, rang=None):
    """Mo'yna tuki."""
    g = Tugun('soch')
    c = g.n('Attribute', {'attribute_name': 'rang'}).outputs[0] if not rang else lin(rang)
    h = g.n('HairInfo')
    c = g.mix(g.ramp(h.outputs['Intercept'], 0., .75), g.mix(.8, c, (.0, .0, .0, 1)), c)
    s = g.n('BsdfHairPrincipled', {'parametrization': 'COLOR'})
    g.t.links.new(c, s.inputs['Color']); s.inputs['Roughness'].default_value = rough; s.inputs['Radial Roughness'].default_value = .5
    g.n('OutputMaterial', Surface=g.n('MixShader', i0=.45, i1=s.outputs[0], i2=g.n('BsdfPrincipled', Base_Color=c, Roughness=.6).outputs[0]).outputs[0])
    return g.m


def somon_m(rough=.45):
    g = Tugun('somon')
    c = g.n('Attribute', {'attribute_name': 'rang'}).outputs[0]
    a = g.n('AmbientOcclusion', {'samples': 4}, Distance=.2).outputs['AO']
    c = g.mix(g.n('MapRange', i0=a, i1=.0, i2=.7).outputs[0], g.mix(1., c, (.22, .14, .07, 1), 'MULTIPLY'), c)
    g.n('OutputMaterial', Surface=g.n('BsdfPrincipled', Base_Color=c, Roughness=rough).outputs[0])
    return g.m


def glb(yol, tek=None, nor=None, orm=None, sok='turish-loop', kadr=1, yonma=True):
    """Tayyor modelni oladi; tek — alohida PNG/WebP tekstura."""
    eski = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=yol)
    y = [o for o in bpy.data.objects if o not in eski]
    for o in list(y):
        if o.name.startswith('Icosphere'): y.remove(o); bpy.data.objects.remove(o)
    if tek:
        m = teks_m(tek, nor, orm)
        for o in y:
            if o.type == 'MESH':
                o.data.materials.clear(); o.data.materials.append(m)
    return y


def poz(arm, amal, kadr):
    """Skeletni klipning kadriga qo'yadi (kadr 0..1)."""
    ad = arm.animation_data or arm.animation_data_create()
    for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
    a = next(x for x in bpy.data.actions if x.name.startswith(amal)); ad.action = a
    if a.slots: ad.action_slot = a.slots[0]
    f = a.frame_range[0] + (a.frame_range[1] - a.frame_range[0]) * kadr
    bpy.context.scene.frame_set(int(f), subframe=f - int(f)); bpy.context.view_layer.update()


def ulash(y, arm):
    """'nom__suyak' anjomini skelet suyagiga (hozirgi holatida) ulaydi."""
    for o in y:
        b = o.name.split('__')[-1].split('.')[0]
        if o.type == 'MESH' and b in arm.pose.bones:
            pb = arm.pose.bones[b]; o.parent = None
            o.matrix_world = arm.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ Matrix.Translation(o.location)


def teks_m(tek, nor=None, orm=None, rough=.75, ao=.45, aod=.12, sheen=.0, yor=1.):
    g = Tugun('teks')
    im = lambda p, d=False: (lambda i: (setattr(i.colorspace_settings, 'name', 'Non-Color') if d else None, i)[1])(bpy.data.images.load(p, check_existing=True))
    c = g.n('TexImage', {'image': im(tek) if isinstance(tek, str) else tek}).outputs[0]
    if yor != 1: c = g.mix(1., c, (yor, yor, yor, 1), 'MULTIPLY')
    a = g.n('AmbientOcclusion', {'samples': 4}, Distance=aod).outputs['AO']
    a = g.n('MapRange', i0=a, i1=.05, i2=.8, i3=1 - ao, i4=1.).outputs[0]
    c = g.mix(1., c, g.n('CombineColor', i0=a, i1=a, i2=a).outputs[0], 'MULTIPLY')
    b = g.n('BsdfPrincipled', Base_Color=c, Roughness=rough)
    b.inputs['Sheen Weight'].default_value = sheen
    if nor:
        g.t.links.new(g.n('NormalMap', Color=g.n('TexImage', {'image': im(nor, True)}).outputs[0]).outputs[0], b.inputs['Normal'])
    if orm:
        s = g.n('SeparateColor', i0=g.n('TexImage', {'image': im(orm, True)}).outputs[0])
        g.t.links.new(s.outputs[1], b.inputs['Roughness']); g.t.links.new(s.outputs[2], b.inputs['Metallic'])
    g.n('OutputMaterial', Surface=b.outputs[0])
    return g.m


# ---------- kadr va chizish ----------
def nuqtalar(faqat=None):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); L = []
    for o in bpy.context.scene.objects:
        if o.hide_render or o.type not in ('MESH', 'CURVE', 'CURVES') or o.get('kadrsiz'): continue
        mw = np.array(o.matrix_world)
        if o.type == 'CURVES':
            a = o.data.attributes['position'].data; V = np.empty(len(a) * 3, np.float32); a.foreach_get('vector', V)
        else:
            e = o.evaluated_get(dg); me = e.to_mesh(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); e.to_mesh_clear()
        L.append(V.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3])
    return np.concatenate(L)


def uchburchak():
    """Soya uchun: hamma uchburchak uchlari (3*n, 3)."""
    dg = bpy.context.evaluated_depsgraph_get(); L = []
    for o in bpy.context.scene.objects:
        if o.hide_render or o.type not in ('MESH', 'CURVE') or not o.visible_camera or o.get('soyasiz'): continue
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); mw = np.array(o.matrix_world)
        V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); T = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', T)
        L.append((V.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3])[T]); e.to_mesh_clear()
    return np.concatenate(L)


def chiz(nom):
    t0 = time.time(); S = SOZ; sc = bpy.context.scene
    P = nuqtalar()
    if S['tor']: P = P[S['tor'](P)]
    lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; R = np.linalg.norm(P - c, axis=1).max()
    az, el = math.radians(S['az']), math.radians(S['el'])
    d = Vector((sin(az) * cos(el), -cos(az) * cos(el), sin(el)))  # markazdan kameraga
    cam = bpy.data.objects.new('kam', bpy.data.cameras.new('kam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = Vector(c) + d * R * S.get('uzoq', 6.5)
    q = (-d).to_track_quat('-Z', 'Y'); cam.rotation_euler = q.to_euler()
    cam.data.clip_end = 1000 * R; cam.data.clip_start = .01 * R; cam.data.sensor_width = 36
    M = np.array(q.to_matrix()); L = (P - np.array(cam.location)) @ M
    X, Y = L[:, 0] / -L[:, 2], L[:, 1] / -L[:, 2]
    x0, x1, y0, y1 = X.min(), X.max(), Y.min(), Y.max(); w = max(x1 - x0, y1 - y0) / .86
    cam.data.lens = 36 / w; cam.data.shift_x = (x0 + x1) / 2 / w; cam.data.shift_y = (y0 + y1) / 2 / w
    o_, u_, b_ = Vector(M[:, 0]), Vector(M[:, 1]), d

    def yor(v, e, s, rg):
        li = bpy.data.lights.new('y', 'AREA'); li.energy = e * R * R * S['kuch']; li.size = s * R; li.color = rg
        a = bpy.data.objects.new('y', li); sc.collection.objects.link(a)
        a.location = Vector(c) + (o_ * v[0] + u_ * v[1] + b_ * v[2]) * R
        a.rotation_euler = (Vector(c) - a.location).to_track_quat('-Z', 'Y').to_euler()
    yor((-2.6, 3.2, 2.4), 330, 1.5, (1, .86, .68))        # asosiy: chap-tepa, iliq
    yor((3.6, .6, 2.2), 75, 3, (.62, .78, 1))             # to'ldiruvchi: o'ng, sovuq
    yor((1.8, 2.6, -3.2), 260, 1.6, (1, .93, .82))        # orqa qirra nuri
    yor((-3.2, .4, -2.2), 90, 1.4, (.8, .88, 1))
    w_ = sc.world = bpy.data.worlds.new('w'); w_.use_nodes = True; t = w_.node_tree
    t.nodes.clear(); g = Tugun.__new__(Tugun); g.t = t
    z = g.n('SeparateXYZ', i0=g.n('TexCoord').outputs['Generated']).outputs[2]
    r = g.mix(g.ramp(z, -.25, .7), lin('#3a2a1e'), lin('#c9d4e2'))
    g.n('OutputWorld', Surface=g.n('Background', Color=r, Strength=.42 * S['kuch']).outputs[0])
    if S['soya']:  # yer: kameraga ko'rinmaydi, faqat ostini qoraytiradi va iliq nur qaytaradi; soyani post.py chizadi
        er = obyekt([(c[0] + x * R * 9, c[1] + y * R * 9, lo[2] - .002 * R) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], mat('#8a7255', var=0, ao=0))
        er.visible_camera = False
        nq = Vector((-2.6, 3.2, 2.4)); ld = (o_ * nq[0] + u_ * nq[1] + b_ * nq[2]).normalized(); T = uchburchak()
        def yerga(Q_, yo):
            h = Q_[:, 2:3] - lo[2]; z = Q_ - h * np.array(yo)[None] / max(yo[2], .3); z[:, 2] = lo[2]
            q_ = (z - np.array(cam.location)) @ M; q_ = np.stack([q_[:, 0] / -q_[:, 2], q_[:, 1] / -q_[:, 2]], 1)
            return np.stack([(q_[:, 0] - (x0 + x1) / 2) / w + .5, .5 - (q_[:, 1] - (y0 + y1) / 2) / w], 1)
        h = (T[:, 2] - lo[2]) / R
        np.savez_compressed(f'{XOM}/{nom}.npz', uz=yerga(T, (ld.x * .7, ld.y * .7, ld.z)), tik=yerga(T, (0, 0, 1)), h=h)
    elif os.path.exists(f'{XOM}/{nom}.npz'):
        os.remove(f'{XOM}/{nom}.npz')
    open(f'{XOM}/{nom}.tur', 'w').write('byust' if S['byust'] else 'yer' if S['soya'] else 'osma')
    r_ = sc.render; r_.engine = 'CYCLES'; r_.film_transparent = True
    r_.resolution_x = r_.resolution_y = S['px']; r_.image_settings.file_format = 'PNG'
    r_.image_settings.color_mode = 'RGBA'; r_.image_settings.color_depth = '16'
    cy = sc.cycles; cy.device = 'CPU'; cy.samples = S['spp']; cy.use_denoising = True; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .05
    cy.max_bounces = 6; cy.diffuse_bounces = 2; cy.glossy_bounces = 3; cy.transparent_max_bounces = 12; cy.sample_clamp_indirect = 4
    cy.caustics_reflective = cy.caustics_refractive = False
    r_.threads_mode = 'FIXED'; r_.threads = 2
    sc.view_settings.view_transform = S.get('vt', 'Khronos PBR Neutral'); sc.view_settings.exposure = S.get('exp', 0)
    r_.filepath = f'{XOM}/{nom}.png'; bpy.ops.render.render(write_still=True)
    print(f'BELGI {nom} {time.time() - t0:.1f}s', flush=True)
