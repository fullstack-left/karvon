"""Zich to'r -> o'yin uchun yengil to'r (yarmi), UV. Natija: /tmp/ot_ish/tor.npz"""
import bpy, bmesh, sys, os, numpy as np, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.append('/usr/local/lib/python3.13/site-packages')     # scipy bpy muhitida yo'q
import shakl
W = '/tmp/ot_ish/'
NEAR, MID, FAR = 2745, 895, 208          # yarim otdagi uchburchaklar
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
    x, s, u = P[:, 0], P[:, 1], P[:, 2]; hl = shakl.head_local(P); hx, hs, hv = hl.T
    w = np.full(len(P), .015)
    hd = (hx > -.05) & (x > .86) & (u > 1.45); w[hd] = .09                              # bosh
    w[hd & (hx > .42)] = .17                                                           # tumshuq
    w[hd & (np.hypot(hx - .188, hv - .033) < .050) & (hs > .05)] = .36                  # ko'z
    w[(hv > .085) & (hs > .035) & (hx < .05) & (hx > -.10) & (u > 2.0)] = .16           # quloq
    w[(u > 1.55) & (s < .02) & (x < .95) & ~hd] = .025                                  # yol
    w[(u < .84) & (x > .2)] = .06; w[(u < .84) & (x < -.3) & (x > -.80)] = .06
    w[((np.abs(u - .45) < .10) & (x > .2)) | ((np.abs(u - .58) < .11) & (x < -.3) & (x > -.78))] = .10    # tizza, sakrash bo'g'ini
    w[(u < .21) & (x > -.8)] = .13                                                      # to'piq va tuyog'
    w[(u > .84) & (u < 1.1) & (((x > .3) & (x < .62)) | ((x < -.25) & (x > -.75)))] = .04
    w[(x < -.80) & (u < 1.30)] = .03
    return w
def reduce(tris, name, k=1.0):
    o = bpy.data.objects.new(name, m.copy()); sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o
    P = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', P); P = P.reshape(-1, 3)
    g = o.vertex_groups.new(name='z'); w = 1 - density(P) * k
    for q in np.unique(np.round(w, 3)): g.add(np.nonzero(np.round(w, 3) == q)[0].tolist(), float(q), 'REPLACE')
    md = o.modifiers.new('d', 'DECIMATE'); md.ratio = tris / len(o.data.polygons); md.vertex_group = 'z'; md.vertex_group_factor = 1.0; md.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
    b = bmesh.new(); b.from_mesh(me); zmin = .030 if name == 'far' else .010
    for x in b.verts:
        if x.co.z < zmin: x.co.z = 0
        if x.is_boundary or x.co.y < .0012: x.co.y = 0
    bmesh.ops.delete(b, geom=[q for q in b.faces if all(x.co.y == 0 for x in q.verts)], context='FACES')
    bmesh.ops.dissolve_degenerate(b, dist=.0008, edges=b.edges); bmesh.ops.triangulate(b, faces=b.faces); b.to_mesh(me); b.free()
    return me
def arr(me):
    P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P)
    F = np.empty(len(me.polygons) * 3, np.int32); me.polygons.foreach_get('vertices', F); return P.reshape(-1, 3), F.reshape(-1, 3)
def rep(P, F):
    c = P[F].mean(1); x, y, z = c.T; hx, hs, hv = shakl.head_local(c).T
    hd = (hx > -.05) & (x > .86) & (z > 1.45); ey = hd & (np.hypot(hx - .188, hv - .033) < .05) & (hs > .05); ea = (hv > .088) & (hs > .034) & (hx < .06) & hd; fl = (z < .84) & (x > .2); hh = (z < .84) & (x < -.3) & (x > -.785); tl = x < -.80
    return dict(n=len(F), bosh=int(hd.sum()), koz=int(ey.sum()), quloq=int(ea.sum()), old=int(fl.sum()), orqa=int(hh.sum()), dum=int(tl.sum()), qolgan=int((~(hd | fl | hh | tl)).sum()))
near = reduce(NEAR, 'near')
P, F = arr(near); print('yaqin', len(P), len(F)); print(rep(P, F))
np.savez(W + 'near_raw.npz', v=P, f=F)
out = {'v': P, 'f': F}
for nm, t in (('mid', MID), ('far', FAR)):
    a, b = arr(reduce(t, nm, .75 if nm == 'mid' else .30)); print(nm, len(a), len(b)); out[nm + '_v'] = a; out[nm + '_f'] = b
np.savez(W + 'tor0.npz', **out)
if len(sys.argv) > 1 and sys.argv[1] == 'tor': sys.exit()

# ---------- UV ----------
from mathutils.bvhtree import BVHTree
from mathutils import Vector
hl = lambda c: shakl.head_local(c)
def label(P, F):
    c = P[F].mean(1); n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    x, y, z = c.T; hx, hs, hv = hl(c).T; lab = np.zeros(len(F), int)                    # 0 gavda va bo'yin
    lab[((hx + .045) * .235 + (hv - .11) * .12 > 0) & (x > .84) & (z > 1.4) & (hv > -.190)] = 1         # 1 bosh
    lab[(lab == 1) & (hv > .088) & (hs > .034) & (hx < .06)] = 2                         # 2 quloq
    fx, fs, fr = axis_at(shakl.FORE, z); lab[(x > .2) & (x < .62) & (z < .845) & (np.hypot(x - fx, y - fs) < fr * 2 + .03)] = 4
    hx_, hs_, hr = axis_at(shakl.HIND, z); lab[(x < -.2) & (x > -.785) & (z < .90) & (np.hypot(x - hx_, y - hs_) < hr * 2.2 + .03)] = 5
    tq = np.asarray(shakl.TAIL); ta = np.interp(-z, -tq[:, 2], tq[:, 0]); ra = np.interp(-z, -tq[:, 2], tq[:, 3]); rb = np.interp(-z, -tq[:, 2], tq[:, 4])
    lab[(z < 1.335) & (x < -.72) & (np.hypot((x - ta) / (ra * 1.12 + .010), y / (rb * 1.12 + .012)) < 1.12)] = 6      # 6 dum
    lab[(z < .98) & (x < -.785) & (y < .085)] = 6
    lab[(z < .010) & (n[:, 2] < -.6)] = 7
    return lab, c, n
def axis_at(T, zz): T = np.asarray(T); i = np.argsort(T[:, 2]); return np.interp(zz, T[i, 2], T[i, 0]), np.interp(zz, T[i, 2], T[i, 1]), np.interp(zz, T[i, 2], T[i, 3])
o = bpy.data.objects.new('near', near); sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
def fans(F, fi, bad=()):
    """bitta nuqta atrofidagi uchburchaklar (fi) qirra orqali nechta to'daga bo'linadi"""
    left = set(fi); out_ = []
    while left:
        st_ = [left.pop()]; g = []
        while st_:
            x = st_.pop(); g.append(x); nb = [y for y in left if len(k_ := frozenset(map(int, set(F[x]) & set(F[y])))) >= 2 and k_ not in bad]; left -= set(nb); st_ += nb
        out_.append(g)
    return sorted(out_, key=len, reverse=True)
def around(F):
    A_ = {}
    for i, t_ in enumerate(F):
        for v_ in t_: A_.setdefault(int(v_), []).append(i)
    return A_
near.update(); P, F = arr(near); F = F.copy(); add = []           # faqat bir nuqtada tutashgan joylarni ajratamiz (yoyish buzilmasin)
from collections import Counter
EC = Counter(frozenset((int(t_[i]), int(t_[(i + 1) % 3]))) for t_ in F for i in range(3)); EB = {k_ for k_, x_ in EC.items() if x_ > 2}; F_ = F.copy(); print('ko\'p yuzli qirra', len(EB))
for v_, fi in around(F_).items():
    for g in fans(F_, fi, EB)[1:]:
        for i in g: F[i][F[i] == v_] = len(P) + len(add)
        add.append(P[v_])
if add: P = np.concatenate([P, np.array(add, np.float32)])
print('ajratilgan nuqta', len(add)); near.clear_geometry(); near.from_pydata(P.tolist(), [], F.tolist()); near.update(); P, F = arr(near); lab, c, n = label(P, F)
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
for _ in range(12):                                       # yorliq to'dalari ham bir nuqtada tutashmasin, mayda orolcha qolmasin
    ch = 0
    for v_, fi in around(F).items():
        for L_ in set(lab[fi].tolist()):
            q = [i for i in fi if lab[i] == L_]
            for g in fans(F, q)[1:]:
                nb = [int(lab[y]) for x in g for y in fi if y not in g and len(set(F[x]) & set(F[y])) >= 2 and lab[y] != L_]
                if nb: lab[g] = max(set(nb), key=nb.count); ch += 1
    if not ch: break
print('yorliq tuzatishlari tugadi, aylanish', _)
lab[(lab == 5) & (c[:, 2] < .47)] = 8                       # 8: orqa oyoq pasti, o'ng tomonga alohida joy (bitta oq paypoq uchun)
for e in bm.edges:
    e.seam = False
    if len(e.link_faces) == 2:
        a, b = (g.index for g in e.link_faces)
        if lab[a] != lab[b]: e.seam = True; continue
        # oyoqlarda ichki-orqa tomonda bitta chok
        if lab[a] in (4, 5, 8):
            T, off = (shakl.FORE, .0) if lab[a] == 4 else (shakl.HIND, .0)
            ax, as_, _ = axis_at(T, c[[a, b], 2]); r = c[[a, b], 0] - ax - off; s_ = c[[a, b], 1] - as_
            if r[0] * r[1] < 0 and s_.max() < 0: e.seam = True
        if lab[a] == 2 and n[a][0] * n[b][0] < 0 and abs(n[a][0] - n[b][0]) > .5: e.seam = True
# 8-qismning nusxasi (o'ng oyoq): faqat UV joylash uchun
nF = len(F); dup = np.nonzero(lab == 8)[0]; vm = {}
for i in dup:
    q = []
    for v0 in F[i]:
        if v0 not in vm: vm[v0] = bm.verts.new(P[v0] + [0, 2, 0])
        q.append(vm[v0])
    bm.faces.new(q)
bm.verts.index_update(); bm.faces.index_update(); bm.edges.index_update(); bm.faces.ensure_lookup_table()
bm.edges.ensure_lookup_table(); mp = {}
for e in bm.edges:
    if e.index is not None and e.seam: mp[tuple(sorted(tuple(np.round(v0.co, 5)) for v0 in e.verts))] = 1
for e in bm.edges:
    if e.verts[0].co.y > 1 and tuple(sorted(tuple(np.round(v0.co - Vector((0, 2, 0)), 5)) for v0 in e.verts)) in mp: e.seam = True
bm.to_mesh(near); bm.free(); near.update(); P0, F0, lab0 = P, F, lab; P, F = arr(near); lab = np.concatenate([lab, np.full(len(dup), 8)])
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
near.uv_layers.new(name='uv') if not near.uv_layers else None
bpy.ops.object.mode_set(mode='OBJECT')
def uvs(): U = np.empty(len(near.loops) * 2, np.float32); near.uv_layers[0].uv.foreach_get('vector', U); return U.reshape(-1, 3, 2)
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
def stretch(Uq, Pq):
    """cho'zilish o'lchovi (simmetrik Dirixle), kichigi yaxshi; ag'darilgan uchburchakka jarima"""
    if not np.isfinite(Uq).all() or np.ptp(Uq) < 1e-6 or .5 * np.abs(np.cross(np.pad(Uq[:, 1] - Uq[:, 0], ((0, 0), (0, 1))), np.pad(Uq[:, 2] - Uq[:, 0], ((0, 0), (0, 1))))).sum() < 1e-9: return 1e9
    e1, e2 = Pq[:, 1] - Pq[:, 0], Pq[:, 2] - Pq[:, 0]; X = e1 / np.maximum(np.linalg.norm(e1, axis=1), 1e-9)[:, None]; nn = np.cross(e1, e2); A = np.maximum(np.linalg.norm(nn, axis=1), 1e-10); Y = np.cross(nn / A[:, None], X)
    D = np.stack([np.stack([(e1 * X).sum(1), (e2 * X).sum(1)], 1), np.stack([(e1 * Y).sum(1), (e2 * Y).sum(1)], 1)], 1); W = np.stack([Uq[:, 1] - Uq[:, 0], Uq[:, 2] - Uq[:, 0]], 2)
    det = D[:, 0, 0] * D[:, 1, 1] - D[:, 0, 1] * D[:, 1, 0]; det = np.where(np.abs(det) < 1e-12, 1e-12, det); I = np.stack([np.stack([D[:, 1, 1], -D[:, 0, 1]], 1), np.stack([-D[:, 1, 0], D[:, 0, 0]], 1)], 1) / det[:, None, None]
    J = W @ I; dj = np.linalg.det(J); J = J / np.sqrt((np.abs(dj) * A).sum() / A.sum()); s = np.maximum(np.linalg.svd(J, compute_uv=False), 1e-3); return ((np.minimum(s ** 2, 50) + np.minimum(s ** -2., 50)).sum(1) * A).sum() / A.sum() + 40 * (np.sign(dj) != np.sign(np.median(dj))).mean()
VAR = []
for kw in (dict(method='MINIMUM_STRETCH', iterations=40), dict(method='ANGLE_BASED'), dict(method='ANGLE_BASED', fill_holes=False), dict(method='CONFORMAL')):
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(margin=.004, **kw); bpy.ops.object.mode_set(mode='OBJECT'); VAR.append(uvs())
U = VAR[1].copy(); isl = islands(U, F); ids = np.unique(isl)
for i in ids:                                   # har orol uchun eng kam cho'zilgan usul
    q = isl == i; sc_ = [stretch(V_[q], P[F[q]]) for V_ in VAR]; b_ = int(np.argmin(sc_)); U[q] = VAR[b_][q]; print('orol', int(q.sum()), lab[q][0], np.round(sc_, 2), '->', b_)
    U[q] += int(i) * 3.0
isl = islands(U, F); ids, cnt = np.unique(isl, return_counts=True); print('orollar', len(ids), sorted(cnt.tolist(), reverse=True)[:20])
def area2(U): return .5 * np.abs((U[:, 1, 0] - U[:, 0, 0]) * (U[:, 2, 1] - U[:, 0, 1]) - (U[:, 1, 1] - U[:, 0, 1]) * (U[:, 2, 0] - U[:, 0, 0]))
A3 = .5 * np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1)
SC = {0: 1., 1: 1.75, 2: 1.2, 4: 1.1, 5: 1.05, 6: .8, 7: .4, 8: 1.1}
for i in ids:
    q = isl == i; k = np.sqrt(A3[q].sum() / max(area2(U[q]).sum(), 1e-12)) * SC[np.bincount(lab[q]).argmax()]; mn = U[q].mean((0, 1)); U[q] = (U[q] - mn) * k + i * .01
near.uv_layers[0].uv.foreach_set('vector', U.reshape(-1).astype(np.float32))
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(rotate=True, rotate_method='ANY', scale=True, margin=.006, margin_method='FRACTION', shape_method='CONCAVE')
bpy.ops.object.mode_set(mode='OBJECT'); U = uvs()
st = area2(U) / np.maximum(A3, 1e-9); print('to\'ldirilgan', area2(U).sum(), 'zichlik nisbati %', np.percentile(st / np.median(st), [1, 10, 50, 90, 99]).round(2))
sgn = (U[:, 1, 0] - U[:, 0, 0]) * (U[:, 2, 1] - U[:, 0, 1]) - (U[:, 1, 1] - U[:, 0, 1]) * (U[:, 2, 0] - U[:, 0, 0]); print('teskari', (sgn < 0).sum())
UR = U[:nF].copy(); UR[dup] = U[nF:]; P, F, U, lab = P0, F0, U[:nF], lab0
isl = islands(U, F); ids = np.unique(isl); isl = np.searchsorted(ids, isl)
out.update(v=P, f=F, uv=U, uvr=UR, isl=isl, lab=lab)
# ---------- yengil nusxalar UV'si: har uchburchak bitta oroldan oladi ----------
from mathutils.geometry import barycentric_transform
glob = BVHTree.FromPolygons(P.tolist(), F.tolist())
per = {}
for i in range(len(ids)):
    fi = np.nonzero(isl == i)[0]; per[i] = (fi, BVHTree.FromPolygons(P.tolist(), F[fi].tolist()))
big = {i for i in per if len(per[i][0]) >= 12}
for nm in ('mid', 'far'):
    a, b = out[nm + '_v'], out[nm + '_f']; uv = np.zeros((len(b), 3, 2), np.float32); uvr = uv.copy()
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
            w = barycentric_transform(loc, *(Vector(q) for q in T.tolist()), *(Vector((float(q[0]), float(q[1]), 0)) for q in UR[fi[j]])); uvr[i, k] = w[:2]
    out[nm + '_uv'] = uv; out[nm + '_uvr'] = uvr
np.savez(W + 'tor.npz', **out)

