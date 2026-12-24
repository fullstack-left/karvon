"""Anjom uchun umumiy asboblar (otning 6_anjom.py sidan): to'r yig'ish, teriga yopishtirish (trace), eksport."""
import bpy, bmesh, os, numpy as np
from mathutils import Vector
import shakl
S = shakl.build(); V3 = lambda *a: np.array(a, float); PI = np.pi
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
def sack(M, c, L, H, D, U, g=1, tilt=0., ns=8, xs=(-1, -.90, -.72, -.35, .35, .72, .90, 1), pin=(), ax=None, pw=2.6, sag=.10):
    """to'la qop: c markaz, L H D yarim o'lchamlar (bo'yi, balandligi, qalinligi), U tekstura"""
    P = []; Q = []; ax = V3(1, 0, 0) if ax is None else ax; sd = np.cross(V3(0, 0, 1), ax); n = len(xs)
    for k, x in enumerate(xs):
        e = max(1 - abs(x) ** 4.2, 0) ** .5; e = .10 + .90 * e; e *= 1 - .10 * np.exp(-(min([abs(x - q) for q in pin] + [9]) / .07) ** 2); row = []; rq = []
        for j in range(ns + 1):
            a = 2 * PI * j / ns + PI / ns; cz = np.sign(np.cos(a)) * abs(np.cos(a)) ** (2 / pw); cy = np.sign(np.sin(a)) * abs(np.sin(a)) ** (2 / pw); z = cz * H * e - sag * H * (1 - x * x) * (cz < 0); y = cy * D * e
            row.append(c + ax * x * L + sd * (g * (y * np.cos(tilt) - z * np.sin(tilt))) + V3(0, 0, z * np.cos(tilt) + y * np.sin(tilt))); rq.append((U[0] + (U[2] - U[0]) * j / ns, U[1] + (U[3] - U[1]) * (x + 1) / 2))
        P.append(row); Q.append(rq)
    M.grid(P, Q)
    for e, fl in ((0, True), (-1, False)):
        f = [[0, i, i + 1] for i in range(1, ns - 1)]; M.add(P[e][:-1], f, [[(U[0] + 6 + 5 * (q % 3), U[1] + 4 + 5 * (q // 3)) for q in t] for t in f])
def box(M, lo, hi, U, faces='xXyYzZ', R=None, o=None):
    """quti; U: bitta (x0,y0,x1,y1) yoki yuz bo'yicha lug'at. R, o: burish va markaz"""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    Fc = {'x': [(0,1,0),(0,0,0),(0,0,1),(0,1,1)], 'X': [(1,0,0),(1,1,0),(1,1,1),(1,0,1)], 'y': [(0,0,0),(1,0,0),(1,0,1),(0,0,1)], 'Y': [(1,1,0),(0,1,0),(0,1,1),(1,1,1)], 'z': [(0,1,0),(1,1,0),(1,0,0),(0,0,0)], 'Z': [(0,0,1),(1,0,1),(1,1,1),(0,1,1)]}
    for k in faces:
        q = [lo + (hi - lo) * np.array(t) for t in Fc[k]]
        if R is not None: q = [o + R @ (x - o) for x in q]
        u = U[k] if isinstance(U, dict) else U; M.add(q, [[0, 1, 2], [0, 2, 3]], [[(u[0], u[3]), (u[2], u[3]), (u[2], u[1])], [(u[0], u[3]), (u[2], u[1]), (u[0], u[1])]])
def export(MS, origin, png, out, K=1., empties=(), sharp=52, names_axis=None, B=None):
    """MS: Mesh lar. origin(nom) -> tugun joyi (f, s, u). names_axis: suyak o'qidagi to'rlar (jilov)"""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; to = lambda v: Vector((float(v[1]), float(-v[0]), float(v[2]))) * K
    mat = bpy.data.materials.new(os.path.basename(png)[:-4]); mat.use_nodes = True; nt = mat.node_tree; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = 1; bs.inputs['Metallic'].default_value = 0; bs.inputs['Specular IOR Level'].default_value = 0
    ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(png); nt.links.new(ti.outputs[0], bs.inputs['Base Color']); mat.use_backface_culling = True; cnt = {}
    for M in MS:
        o = origin(M.name); V_ = [to(q - o) for q in M.v]; bone = M.name in (names_axis or ())
        if bone: Rb = bpy.types.Bone.MatrixFromAxisRoll(to(B[2] - o).normalized(), 0.).transposed(); V_ = [Vector((q.x, -q.z, q.y)) for q in (Rb @ v0 for v0 in V_)]
        me = bpy.data.meshes.new(M.name); me.from_pydata(V_, [], M.f); me.uv_layers.new(name='uv').uv.foreach_set('vector', np.array([(x / 1024, 1 - y / 1024) for t in M.uv for x, y in t], np.float32).reshape(-1))
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); seen = set()
        for f0 in bm.faces:                                # bo'lak hajmi manfiy bo'lsa, yuzlari ag'darilgan
            if f0 in seen: continue
            st = [f0]; seen.add(f0); isl = []
            while st:
                x = st.pop(); isl.append(x)
                for e in x.edges:
                    for y in e.link_faces:
                        if y not in seen: seen.add(y); st.append(y)
            c = sum((x.calc_center_median() * x.calc_area() for x in isl), Vector()) / max(sum(x.calc_area() for x in isl), 1e-9)
            if sum((x.calc_center_median() - c).dot(x.normal) * x.calc_area() for x in isl) < -1e-9: bmesh.ops.reverse_faces(bm, faces=isl)
        bm.normal_update(); bm.to_mesh(me); bm.free(); me.shade_smooth(); ob = bpy.data.objects.new(M.name, me); ob.location = (0, 0, 0) if bone else to(o); sc.collection.objects.link(ob); me.materials.append(mat); me.set_sharp_from_angle(angle=np.radians(sharp)); cnt[M.name] = len(me.polygons)
    for n, p in empties: ob = bpy.data.objects.new(n, None); ob.location = to(p); sc.collection.objects.link(ob)
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_yup=True, export_normals=True, export_animations=False, export_apply=False, export_materials='EXPORT'); print(os.path.basename(out), os.path.getsize(out) // 1024, 'KB', cnt, 'jami', sum(cnt.values())); return cnt
