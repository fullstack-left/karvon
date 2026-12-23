"""Zich to'r -> o'yin uchun yengil to'r (yarmi), UV. Natija: /tmp/tuya_ish/tor.npz"""
import bpy, bmesh, sys, os, numpy as np, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
W = '/tmp/tuya_ish/'
NEAR, MID, FAR = 3850, 1240, 245          # yarim tuyadagi uchburchaklar
d = np.load(W + 'zich.npz'); v, f = d['v'], d['f']
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
m = bpy.data.meshes.new('z'); m.from_pydata(v.tolist(), [], f.tolist())   # bu yerda x=f, y=s, z=u
bm = bmesh.new(); bm.from_mesh(m); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0006); bmesh.ops.dissolve_degenerate(bm, dist=.0004, edges=bm.edges)
# mayda uzilgan bo'laklarni tashlash
seen = set(); comps = []
bm.verts.ensure_lookup_table()
for v0 in bm.verts:
    if v0.index in seen: continue
    st = [v0]; seen.add(v0.index); c = []
    while st:
        x = st.pop(); c.append(x)
        for e in x.link_edges:
            y = e.other_vert(x)
            if y.index not in seen: seen.add(y.index); st.append(y)
    comps.append(c)
comps.sort(key=len, reverse=True); print('bo\'laklar', [len(c) for c in comps[:6]], len(comps))
for c in comps[1:]: bmesh.ops.delete(bm, geom=c, context='VERTS')
bm.to_mesh(m); bm.free()
def density(P):
    """katta = ko'proq uchburchak qoldiriladi"""
    x, s, u = P[:, 0], P[:, 1], P[:, 2]
    w = np.full(len(P), .02)
    w[(x < 1.2) & (x > .5) & (u < 1.35)] = .0                          # soqol o'zi ko'p uchburchak yeydi
    w[(x > 1.24) & (u > 1.80) & ~((x < 1.36) & (u < 1.90))] = .13      # bosh
    w[(x > 1.34) & (u > 1.80) & (u < 2.06)] = .22                      # yuz
    w[(np.hypot(x - 1.465, u - 1.972) < .055) & (s > .05)] = .36       # ko'z
    w[(u > 1.98) & (x < .8)] = .05                                      # o'rkach uchi
    w[u < .75] = .07
    w[((np.abs(u - .57) < .13) & (x > 0)) | ((np.abs(u - .66) < .14) & (x < 0))] = .12     # tizza, to'piq
    w[(u < 1.25) & (u > .75) & (x < -.25) & (x > -.8)] = .05
    w[u < .10] = .09
    return w
def reduce(tris, name, k=1.0):
    o = bpy.data.objects.new(name, m.copy()); sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o
    P = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', P); P = P.reshape(-1, 3)
    g = o.vertex_groups.new(name='z'); w = 1 - density(P) * k
    for q in np.unique(np.round(w, 3)): g.add(np.nonzero(np.round(w, 3) == q)[0].tolist(), float(q), 'REPLACE')
    md = o.modifiers.new('d', 'DECIMATE'); md.ratio = tris / len(o.data.polygons); md.vertex_group = 'z'; md.vertex_group_factor = 1.0; md.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
    b = bmesh.new(); b.from_mesh(me)
    for x in b.verts:
        if x.is_boundary or x.co.y < .0012: x.co.y = 0
    bmesh.ops.delete(b, geom=[q for q in b.faces if all(x.co.y == 0 for x in q.verts)], context='FACES')
    bmesh.ops.dissolve_degenerate(b, dist=.0008, edges=b.edges); bmesh.ops.triangulate(b, faces=b.faces); b.to_mesh(me); b.free()
    return me
def arr(me):
    P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P)
    F = np.empty(len(me.polygons) * 3, np.int32); me.polygons.foreach_get('vertices', F); return P.reshape(-1, 3), F.reshape(-1, 3)
def rep(P, F):
    c = P[F].mean(1); x, y, z = c.T
    hd = (x > 1.24) & (z > 1.8); ey = hd & (np.hypot(x - 1.465, z - 1.972) < .06) & (y > .05); fl = (z < .75) & (x > 0); hl = (z < 1.0) & (x < -.2) & (x > -.85); tl = (x < -.84)
    return dict(n=len(F), bosh=int(hd.sum()), koz=int(ey.sum()), old=int(fl.sum()), orqa=int(hl.sum()), dum=int(tl.sum()), qolgan=int((~(hd|fl|hl|tl)).sum()))
near = reduce(NEAR, 'near')
P, F = arr(near); print('yaqin', len(P), len(F))
print(rep(P, F))
np.savez(W + 'near_raw.npz', v=P, f=F)
out = {'v': P, 'f': F}
for nm, t in (('mid', MID), ('far', FAR)):
    a, b = arr(reduce(t, nm, .75 if nm == 'mid' else .35)); print(nm, len(a), len(b)); out[nm + '_v'] = a; out[nm + '_f'] = b
np.savez(W + 'tor0.npz', **out)

# ---------- UV ----------
sys.path.append('/usr/local/lib/python3.13/site-packages')     # scipy bpy muhitida bo'lmasa
import shakl
from mathutils.bvhtree import BVHTree
o = bpy.data.objects.new('near', near); sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
near.update(); P, F = arr(near)
c = P[F].mean(1); n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
hl = shakl.head_local(c); x, y, z = c.T
def axis_at(T, zz): T = np.asarray(T); i = np.argsort(T[:, 2]); return np.interp(zz, T[i, 2], T[i, 0]), np.interp(zz, T[i, 2], T[i, 1]), np.interp(zz, T[i, 2], T[i, 3])
lab = np.zeros(len(F), int)                                    # 0 gavda va bo'yin
lab[(z < 1.50) & (z > .7) & (x > .52)] = 0
lab[(x - 1.24) * .55 + (z - 1.83) > 0.03] = 1
lab[(x < 1.0) & (lab == 1)] = 0                                # 1 bosh
ear = (np.hypot(hl[:, 0] + .035, hl[:, 2] - .115) < .062) & (hl[:, 1] > .064) & (hl[:, 2] > .072); lab[ear] = 2
lab[(hl[:, 2] > .100) & ~ear & (hl[:, 0] < .16) & (hl[:, 0] > -.1) & (hl[:, 1] < .07) & (lab == 1)] = 3     # kokil
fx, fs, fr = axis_at(shakl.FORE, z); d = np.hypot(x - fx, y - fs)
fl = (x > .1) & (x < .62) & (z < 1.0) & (d < fr * 1.9 + .02) & ((z < .86) | (y > .10)) & ~((z > .80) & (y < .085)); lab[fl] = 4
hx, hs, hr = axis_at(shakl.HIND, z); hlg = (x < -.2) & (x > -.80) & (z < 1.02) & (np.hypot(x - hx, y - hs) < hr * 2.2 + .03); lab[hlg] = 5
lab[(x < -.855) & (z < 1.40)] = 6
lab[(z < .012) & (n[:, 2] < -.6)] = 7
# orol belgilarini silliqlash (yakka uchburchaklar qo'shnisiga qo'shiladi)
near.calc_loop_triangles(); bm = bmesh.new(); bm.from_mesh(near); bm.faces.ensure_lookup_table(); bm.edges.ensure_lookup_table()
for _ in range(6):
    L2 = lab.copy()
    for fc in bm.faces:
        nb = [lab[g.index] for e in fc.edges for g in e.link_faces if g is not fc]
        if len(nb) >= 2 and nb.count(lab[fc.index]) <= (0 if len(nb) == 2 else 1):
            q = max(set(nb), key=nb.count)
            if nb.count(q) >= 2: L2[fc.index] = q
    lab = L2
for e in bm.edges:
    e.seam = False
    if len(e.link_faces) == 2:
        a, b = (g.index for g in e.link_faces)
        if lab[a] != lab[b]: e.seam = True; continue
        # oyoqlarda ichki-orqa tomonda bitta chok
        if lab[a] in (4, 5):
            T, off = (shakl.FORE, .0) if lab[a] == 4 else (shakl.HIND, .0)
            ax, as_, _ = axis_at(T, c[[a, b], 2]); r = c[[a, b], 0] - ax - off; s_ = c[[a, b], 1] - as_
            if r[0] * r[1] < 0 and s_.max() < 0: e.seam = True
        if lab[a] == 2 and n[a][0] * n[b][0] < 0 and abs(n[a][0] - n[b][0]) > .5: e.seam = True
bm.to_mesh(near); bm.free()
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
near.uv_layers.new(name='uv') if not near.uv_layers else None
bpy.ops.uv.unwrap(method='MINIMUM_STRETCH', margin=.004, iterations=40) if True else None
bpy.ops.object.mode_set(mode='OBJECT')
def uvs(): U = np.empty(len(near.loops) * 2, np.float32); near.uv_layers[0].uv.foreach_get('vector', U); return U.reshape(-1, 3, 2)
U = uvs()
# orollar
def islands(U, F):
    par = np.arange(len(F))
    def fd(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    ed = {}
    for i, t in enumerate(F):
        for k in range(3):
            a, b = t[k], t[(k + 1) % 3]; key = (a, b) if a < b else (b, a); uv = (U[i, k], U[i, (k + 1) % 3]) if a < b else (U[i, (k + 1) % 3], U[i, k])
            if key in ed:
                j, w = ed[key]
                if abs(w[0] - uv[0]).max() < 1e-5 and abs(w[1] - uv[1]).max() < 1e-5: par[fd(i)] = fd(j)
            else: ed[key] = (i, uv)
    return np.array([fd(i) for i in range(len(F))])
isl = islands(U, F); ids, cnt = np.unique(isl, return_counts=True); print('orollar', len(ids), sorted(cnt.tolist(), reverse=True)[:20])
def area2(U): return .5 * np.abs((U[:, 1, 0] - U[:, 0, 0]) * (U[:, 2, 1] - U[:, 0, 1]) - (U[:, 1, 1] - U[:, 0, 1]) * (U[:, 2, 0] - U[:, 0, 0]))
A3 = .5 * np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1)
SC = {0: 1., 1: 1.7, 2: 1.25, 3: 1.2, 4: 1.05, 5: 1.05, 6: .9, 7: .45}
for i in ids:
    q = isl == i; k = np.sqrt(A3[q].sum() / max(area2(U[q]).sum(), 1e-12)) * SC[np.bincount(lab[q]).argmax()]; mn = U[q].mean((0, 1)); U[q] = (U[q] - mn) * k + i * .01
near.uv_layers[0].uv.foreach_set('vector', U.reshape(-1).astype(np.float32))
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(rotate=True, rotate_method='ANY', scale=True, margin=.006, margin_method='FRACTION', shape_method='CONCAVE')
bpy.ops.object.mode_set(mode='OBJECT'); U = uvs()
st = area2(U) / np.maximum(A3, 1e-9); print('to\'ldirilgan', area2(U).sum(), 'zichlik nisbati %', np.percentile(st / np.median(st), [1, 10, 50, 90, 99]).round(2))
sgn = (U[:, 1, 0] - U[:, 0, 0]) * (U[:, 2, 1] - U[:, 0, 1]) - (U[:, 1, 1] - U[:, 0, 1]) * (U[:, 2, 0] - U[:, 0, 0]); print('teskari', (sgn < 0).sum())
isl = islands(U, F); ids = np.unique(isl); isl = np.searchsorted(ids, isl)
out.update(v=P, f=F, uv=U, isl=isl, lab=lab)
# ---------- yengil nusxalar UV'si: har uchburchak bitta oroldan oladi ----------
from mathutils import Vector
from mathutils.geometry import barycentric_transform
glob = BVHTree.FromPolygons(P.tolist(), F.tolist())
per = {}
for i in range(len(ids)):
    fi = np.nonzero(isl == i)[0]; per[i] = (fi, BVHTree.FromPolygons(P.tolist(), F[fi].tolist()))
big = {i for i in per if len(per[i][0]) >= 12}
for nm in ('mid', 'far'):
    a, b = out[nm + '_v'], out[nm + '_f']; uv = np.zeros((len(b), 3, 2), np.float32)
    for i, t in enumerate(b):
        vote = {}
        for w in ((1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)):
            q = sum(w[k] * a[t[k]] for k in range(3)); r = glob.find_nearest(q.tolist()); vote[isl[r[2]]] = vote.get(isl[r[2]], 0) + (1.5 if w[0] == 1/3 else 1)
        for I in sorted(vote, key=vote.get, reverse=True):
            if I in big: break
        else: I = min(big, key=lambda I: per[I][1].find_nearest(q.tolist())[3])
        fi, tr = per[I]
        for k in range(3):
            loc, _, j, _ = tr.find_nearest(a[t[k]].tolist()); T = P[F[fi[j]]]; Tu = U[fi[j]]
            w = barycentric_transform(loc, *(Vector(q) for q in T.tolist()), *(Vector((float(q[0]), float(q[1]), 0)) for q in Tu)); uv[i, k] = w[:2]
    out[nm + '_uv'] = uv
np.savez(W + 'tor.npz', **out)

