"""Yuk va jabduqlar: har to'r nomi "nima__ushlagich". GLB ichida to'r markazi ushlagich nuqtasida turadi,
o'yinda BoneAttachment3D(ushlagich) ichiga transform = birlik qilib qo'yiladi. Natija: ../yuk.glb"""
import bpy, sys, os
D0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D0); sys.path.append('/usr/local/lib/python3.13/site-packages')
import numpy as np, shakl, harakat as hk
from mathutils import Vector
OUT = os.path.dirname(D0) + '/'; S = shakl.build(); V3 = lambda *a: np.array(a, float); PI = np.pi
def sdf(p, skip=('yer',)): p = np.atleast_2d(p).astype(np.float32).copy(); p[:, 1] = np.abs(p[:, 1]); return S(p, skip=skip)
def trace(O, D, r0=.8, off=.0, skip=('yer',)):
    """tashqaridan ichkariga: O + r D nuqta teridan 'off' masofada bo'ladigan eng katta r"""
    O = np.atleast_2d(O).astype(float); D = np.broadcast_to(np.atleast_2d(D), O.shape); rr = np.linspace(r0, 0, 220); out = np.zeros(len(O)); done = np.zeros(len(O), bool)
    for r in rr:
        h = sdf(O + D * r, skip) < off + .002; out[h & ~done] = r; done |= h
        if done.all(): break
    return out
class Mesh:
    def __init__(s, name): s.name = name; s.v = []; s.f = []; s.uv = []
    def add(s, v, f, uv): b = len(s.v); s.v += [np.asarray(q, float) for q in v]; s.f += [[i + b for i in t] for t in f]; s.uv += [[tuple(q) for q in t] for t in uv]
    def grid(s, P, U, cu=False, cv=False, flip=False):
        """P[i][j] nuqtalar, U[i][j] tekstura (piksel)"""
        n, m = len(P), len(P[0]); f = []; uv = []
        for i in range(n - 1):
            for j in range(m - 1):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; q = q[::-1] if flip else q
                a = [q[0], q[1], q[2]], [q[0], q[2], q[3]]
                for t in a:
                    pts = [P[x][y] for x, y in t]
                    if min(np.linalg.norm(np.subtract(pts[k], pts[(k + 1) % 3])) for k in range(3)) < 1e-6: continue
                    f.append([x * m + y for x, y in t]); uv.append([U[x][y] for x, y in t])
        s.add([P[i][j] for i in range(n) for j in range(m)], f, uv)
def tube_m(M, path, rad, n, U, up=V3(0, 1, 0), cap=True, sq=1.):
    """yo'l bo'ylab n qirrali quvur; U=(x0,y0,x1,y1) piksel"""
    path = np.asarray(path, float); rad = np.broadcast_to(rad, len(path)); T = np.gradient(path, axis=0); P = []; Q = []
    for k, (p, t, r) in enumerate(zip(path, T, rad)):
        t = t / np.linalg.norm(t); a = np.cross(up, t); a /= np.linalg.norm(a); b = np.cross(t, a)
        P.append([p + r * (np.cos(x) * a + sq * np.sin(x) * b) for x in np.linspace(0, 2 * PI, n + 1)]); Q.append([(U[0] + (U[2] - U[0]) * j / n, U[1] + (U[3] - U[1]) * k / (len(path) - 1)) for j in range(n + 1)])
    M.grid(P, Q)
    if cap:
        for e, fl in ((0, True), (-1, False)):
            c = P[e][:-1]; f = [[0, i, i + 1] for i in range(1, n - 1)]; f = [t[::-1] for t in f] if fl else f; M.add(c, f, [[(U[0] + 4 + 6 * (x % 3), U[1] + 4 + 6 * (x // 3)) for x in t] for t in f])
def lathe(M, prof, n, U, c, sq=(1., 1.)):
    P = []; Q = []; L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.asarray(prof, float), axis=0).T))]); L /= L[-1]
    for (r, z), l in zip(prof, L): P.append([c + V3(r * sq[0] * np.cos(x), r * sq[1] * np.sin(x), z) for x in np.linspace(0, 2 * PI, n + 1)]); Q.append([(U[0] + (U[2] - U[0]) * j / n, U[1] + (U[3] - U[1]) * l) for j in range(n + 1)])
    M.grid(P, Q)
def strip(M, C, Nn, Wd, hw, th, U, closed=False):
    """tasma: C markaz chizig'i, Nn tashqariga, Wd eniga; qirralari teriga egilgan"""
    P = []; Q = []; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    for c, n, w, l in zip(C, Nn, Wd, L): x = U[0] + l * U[2]; P.append([c - w * hw - n * th, c - w * hw * .86 + n * th, c + w * hw * .86 + n * th, c + w * hw - n * th]); Q.append([(x, U[1] + 2), (x, U[1] + 5), (x, U[3] - 5), (x, U[3] - 2)])
    M.grid(P, Q)
MS = []
# ---------- namat ----------
M = Mesh('namat__egar'); nf, na = 9, 17; ph = np.linspace(-.42, PI + .42, na); cu = np.abs(np.cos(ph)); sm = np.clip((cu - .20) / .60, 0, 1); sm = sm * sm * (3 - 2 * sm)
w = .125 + .395 * sm; fc = -.066 - .05 * sm; X = np.linspace(-1, 1, nf); FF = fc[None] + X[:, None] * w[None]
rnd = (1 - .10 * (np.abs(X)[:, None] ** 4) * (np.abs(ph - PI / 2) > 1.6)[None])
O = np.stack([FF, 0 * FF, 0 * FF + 1.30], -1).reshape(-1, 3); D = np.stack([0 * FF, np.cos(ph)[None] + 0 * FF, np.sin(ph)[None] + 0 * FF], -1).reshape(-1, 3)
r = trace(O, D, .75, .018).reshape(nf, na)
for _ in range(2): q = np.pad(r, 1, mode='edge'); r = np.maximum(r, (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:] + 2 * r) / 6)
P = O.reshape(nf, na, 3) + D.reshape(nf, na, 3) * (r * 1)[..., None]
Us = [[(8 + 1008 * j / (na - 1), 4 + 392 * i / (nf - 1)) for j in range(na)] for i in range(nf)]; M.grid(P, Us, flip=False)
ring = [(i, 0) for i in range(nf)] + [(nf - 1, j) for j in range(1, na)] + [(i, na - 1) for i in range(nf - 2, -1, -1)] + [(0, j) for j in range(na - 2, -1, -1)]
inn = lambda i, j: P[i, j] - D.reshape(nf, na, 3)[i, j] * .030
M.grid([[P[i, j] for i, j in ring], [inn(i, j) for i, j in ring]], [[(4 + 2 * (k % 2), 4) for k in range(len(ring))], [(4 + 2 * (k % 2), 9) for k in range(len(ring))]], flip=False)
# qorin tasmasi
a = np.linspace(-.38, -PI + .38, 11); C0 = np.tile(V3(.10, 0, 1.30), (11, 1)); Da = np.stack([0 * a, np.cos(a), np.sin(a)], 1); C = C0 + Da * trace(C0, Da, .7, .006)[:, None]; strip(M, C, Da, np.tile(V3(1, 0, 0), (11, 1)), .035, .006, (0, 762, 520, 822))
MS.append(M)
# ---------- yog'och egar, ko'rpacha ----------
M = Mesh('egar__egar'); WOOD = (644, 404, 828, 756)
for g in (1, -1): tube_m(M, [V3(.50, g * .352, 1.545), V3(.12, g * .372, 1.555), V3(-.30, g * .372, 1.555), V3(-.70, g * .335, 1.545)], (.021, .024, .024, .021), 6, (644, 404, 740, 756), up=V3(0, 0, 1))
def arch(f, hi):
    a = np.linspace(.42, PI - .42, 11); O = np.tile(V3(f, 0, 1.30), (11, 1)); D = np.stack([0 * a, np.cos(a), np.sin(a)], 1); r = trace(O, D, .75, .030); r = np.minimum(r, .50); r = np.maximum(r, np.convolve(np.pad(r, 1, mode='edge'), [.25, .5, .25], 'valid')); r += hi * np.exp(-((a - PI / 2) / .35) ** 2)
    P = []; Q = []
    for k in range(11):
        c = O[k] + D[k] * r[k]; h = .034; t = .040; P.append([c + V3(sf * h, 0, 0) + D[k] * dz for sf, dz in ((-1, 0), (-1, t), (1, t), (1, 0), (-1, 0))]); Q.append([(652 + 40 * j, 410 + 33 * k) for j in range(5)])
    M.grid(P, Q, flip=True)
    for e in (0, -1): c = P[e][:-1]; f_ = [[0, 1, 2], [0, 2, 3]]; f_ = f_ if e else [t[::-1] for t in f_]; M.add(c, f_, [[(660 + 9 * x, 420) for x in t] for t in f_])
arch(.050, .030); arch(-.186, .030)
n1, n2 = 6, 8; P = []; Q = []
for i in range(n1):
    x = np.linspace(-1, 1, n1)[i]; row = []; rq = []
    for j in range(n2):
        y = np.linspace(-1, 1, n2)[j]; e = np.maximum(0, 1 - np.abs(x) ** 3.2) ** .5 * np.maximum(0, 1 - np.abs(y) ** 3.2) ** .5
        sg = y * .205; zb = 1.30 + trace(V3(-.067 + x * .092, sg, 1.30)[None], V3(0, 0, 1), .75, .004)[0]; row.append(V3(-.067 + x * .092, sg, zb + .012 + .058 * e)); rq.append((896 + y * 122, 924 + x * 94))
    P.append(row); Q.append(rq)
M.grid(P, Q); MS.append(M); seat = max(q[2] for q in P[2]); print('o\'rindiq balandligi', round(seat, 3))
# ---------- toylar (yon yuklar) ----------
def bale(g, nm):
    M = Mesh(nm); xs = np.array([-1, -.96, -.80, -.65, -.50, -.35, 0, .35, .50, .65, .80, .96, 1])
    px = np.array([112, 208, 432, 528]) / 320 - 1; nt = 10; P = []; Q = []
    for x in xs:
        e = max(1 - np.abs(x) ** 5, 0) ** .42 if abs(x) < 1 else 0; pin = 1 - .075 * np.exp(-(np.abs(px - x).min() / .06) ** 2); row = []; rq = []
        for k in range(nt + 1):
            a = 2 * PI * k / nt; c, s_ = np.cos(a), np.sin(a); ex = 2 / 2.7; cz = np.sign(c) * np.abs(c) ** ex; cs = np.sign(s_) * np.abs(s_) ** ex
            h = .245 * (e * .80 + .20 * (abs(x) < 1)) * pin; d = .150 * (e * .82 + .18 * (abs(x) < 1)) * pin; z = cz * h - .012 * (1 - x * x) * (cz < 0); y = cs * d; tl = np.radians(5)
            row.append(V3(-.325 + x * .365, g * (.530 + y * np.cos(tl) - z * np.sin(tl)), 1.285 + z * np.cos(tl) + y * np.sin(tl))); th = a if a <= PI else 2 * PI - a; rq.append((320 + x * 298, 404 + 352 * th / PI))
        P.append(row); Q.append(rq)
    M.grid(P, Q, flip=(g < 0))
    for x0 in (112, 432):                           # yog'ochga ilingan arqon halqasi
        f = -.325 + (x0 / 320 - 1) * .365; tube_m(M, [V3(f, g * .345, 1.52), V3(f, g * .372, 1.592), V3(f, g * .43, 1.568), V3(f, g * .505, 1.515)], .0095, 4, (260, 828, 330, 1000), up=V3(1, 0, 0), cap=False)
    return M
MS += [bale(1, 'yuk_chap__egar'), bale(-1, 'yuk_ong__egar')]
# ---------- meshlar ----------
def skin(g, nm):
    M = Mesh(nm); c = V3(.455, g * .425, 1.0); prof = [(.001, .075), (.055, .085), (.092, .135), (.098, .21), (.082, .30), (.050, .375), (.024, .410), (.020, .435), (.036, .470), (.001, .478)]
    lathe(M, prof, 7, (836, 756, 1020, 404), c, (1.05, .84)); tube_m(M, [c + V3(0, 0, .405), c + V3(0, 0, .435)], .0285, 5, (260, 828, 400, 860), up=V3(1, 0, 0), cap=False)
    tube_m(M, [c + V3(.0, g * -.01, .42), c + V3(0, g * -.030, .50), c + V3(0, g * -.066, .568), c + V3(0, g * -.10, .52)], .008, 4, (260, 828, 330, 1000), up=V3(1, 0, 0), cap=False); return M
MS += [skin(1, 'mesh_chap__egar'), skin(-1, 'mesh_ong__egar')]
# ---------- bo'yinbog' va qo'ng'iroq ----------
nk = ('yer',); o = hk.B['boyinbog'][1]; d = V3(.28, 0, .96); d /= np.linalg.norm(d); e1 = V3(d[2], 0, -d[0]); a = np.linspace(0, 2 * PI, 17); Da = np.cos(a)[:, None] * e1 + np.sin(a)[:, None] * V3(0, 1, 0)
r = trace(np.tile(o, (17, 1)), Da, .32, .006)[:-1]; r = np.maximum.reduce([r, .99 * np.roll(r, 1), .99 * np.roll(r, -1)]); r = np.convolve(np.pad(r, 1, mode='wrap'), [.2, .6, .2], 'valid')[np.r_[0:16, 0]] + .006; C = o + Da * r[:, None]
M = Mesh('tasma__boyinbog'); strip(M, C[::-1], Da[::-1], np.tile(d, (17, 1)), .030, .007, (0, 762, 1000, 822)); MS.append(M)
hang = C[0] + e1 * .012 - d * .02; print('qo\'ng\'iroq nuqtasi', hang.round(3), 'ushlagich', hk.B['qongiroq'][1])
M = Mesh('qongiroq__qongiroq'); c = V3(*hk.B['qongiroq'][1])
lathe(M, [(.001, -.205 + .035), (.052, -.150), (.0815, -.205), (.086, -.200), (.071, -.150), (.060, -.085), (.050, -.045), (.001, -.027)], 11, (4, 1020, 252, 828), c)
tube_m(M, [c + V3(0, -.020, -.034), c + V3(0, -.018, -.004), c + V3(0, .018, -.004), c + V3(0, .020, -.034)], .0065, 3, (4, 840, 60, 880), up=V3(1, 0, 0), cap=False)
lathe(M, [(.001, -.245), (.021, -.226), (.008, -.195), (.004, -.12)], 5, (4, 1000, 60, 900), c); MS.append(M)
# ---------- yugan ----------
M = Mesh('yugan__yugan'); hs = ('yer', 'kokil', 'quloq', 'soqol', 'yol', 'qovoq'); hd = lambda x, v, s=0.: shakl.H(x, v, s); ax = hd(.1, 0) - hd(0, 0); ax /= np.linalg.norm(ax); up = hd(0, .1) - hd(0, 0); up /= np.linalg.norm(up)
def ringh(cx, cv, tilt, n, hw, u0):
    o = hd(cx, cv); u1 = up * np.cos(tilt) + ax * np.sin(tilt); w = ax * np.cos(tilt) - up * np.sin(tilt); a = np.linspace(0, 2 * PI, n + 1); D = np.cos(a)[:, None] * u1 + np.sin(a)[:, None] * V3(0, 1, 0)
    r = trace(np.tile(o, (n + 1, 1)), D, .26, .003, hs); r = np.maximum(r, np.convolve(np.pad(r[:-1], 1, mode='wrap'), [.2, .6, .2], 'valid')[np.r_[0:n, 0]]); C = o + D * r[:, None]; strip(M, C, D, np.tile(w, (n + 1, 1)), hw, .0045, (u0, 762, 1000, 822)); return C
c1 = ringh(.335, -.018, 0., 10, .0125, 0); c2 = ringh(.030, -.020, -.10, 10, .0125, 300)
def tassel(p, L, r): lathe(M, [(.001, 0), (r * .55, -.006), (r * .45, -.016), (r, -L * .55), (r * 1.1, -L), (.001, -L * .97)], 4, (516, 828, 764, 1020), p)
for g in (1, -1):
    x = np.linspace(.335, .035, 6); v = np.interp(x, [.035, .2, .335], [-.030, -.030, -.015]); O = np.array([hd(a, b) for a, b in zip(x, v)]); r = trace(O, V3(0, g, 0), .2, .003, hs); C = O + V3(0, g, 0) * r[:, None]
    C, Wd = (C, np.tile(up, (6, 1))); strip(M, C if g > 0 else C, np.tile(V3(0, g, 0), (6, 1)), Wd * g, .0115, .0045, (0, 762, 1000, 822))
    for q, L, rr in ((C[0], .085, .015), (C[2], .065, .012), (C[4], .10, .017)): tassel(q + V3(0, g * .012, -.008), L, rr)
q = hd(.055, .094); r = trace(q[None] - up * .05, up, .2, .002, ('yer', 'kokil'))[0]
MS.append(M)
# ---------- yetak arqoni ----------
M = Mesh('arqon__arqon'); c = V3(*hk.B['arqon'][1]); j = hd(.335, 0); chin = c1[5]; print('iyak ostidagi halqa', chin.round(3), 'ushlagich', c)
t = np.linspace(0, 1, 7); pth = np.stack([c[0] - .10 * t ** 1.6, 0 * t, c[2] + .01 - .40 * t], 1); tube_m(M, pth, .0105, 5, (260, 828, 330, 1016), cap=False)
lathe(M, [(.001, .020), (.021, .008), (.023, -.010), (.012, -.024), (.020, -.075), (.001, -.078)], 5, (260, 828, 500, 1000), pth[-1]); lathe(M, [(.001, .020), (.018, .008), (.018, -.008), (.001, -.018)], 5, (260, 828, 420, 900), pth[0]); MS.append(M)
# ---------- Blender, eksport ----------
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; to = lambda v: Vector((float(v[1]), float(-v[0]), float(v[2])))
mat = bpy.data.materials.new('yuk'); mat.use_nodes = True; nt = mat.node_tree; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = 1; bs.inputs['Metallic'].default_value = 0; bs.inputs['Specular IOR Level'].default_value = 0
ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(OUT + 'yuk.png'); nt.links.new(ti.outputs[0], bs.inputs['Base Color']); mat.use_backface_culling = True; tot = 0
import bmesh
for M in MS:
    o = hk.B[M.name.split('__')[1]][1]; me = bpy.data.meshes.new(M.name); me.from_pydata([to(q - o) for q in M.v], [], M.f); me.uv_layers.new(name='uv').uv.foreach_set('vector', np.array([(x / 1024, 1 - y / 1024) for t in M.uv for x, y in t], np.float32).reshape(-1))
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces)
    # yopiq bo'laklarda normalni tashqariga qaratish
    seen = set()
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
    bpy_ob = bpy.data.objects.new(M.name, me); bpy_ob.location = to(o); sc.collection.objects.link(bpy_ob); me.materials.append(mat); me.set_sharp_from_angle(angle=np.radians(62)); tot += len(me.polygons); print(M.name, len(me.polygons))
print('jami', tot); bpy.ops.wm.save_as_mainfile(filepath='/tmp/tuya_ish/yuk.blend')
bpy.ops.export_scene.gltf(filepath=OUT + 'yuk.glb', export_format='GLB', export_yup=True, export_normals=True, export_animations=False, export_apply=False); print('GLB', os.path.getsize(OUT + 'yuk.glb') // 1024, 'KB')
