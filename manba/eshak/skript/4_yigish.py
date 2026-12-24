"""Skelet, og'irliklar, harakatlar va GLB. Natija: ../eshak.glb"""
import bpy, sys, os
D0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D0)
import numpy as np, math
from mathutils import Matrix, Vector
sys.path.append('/usr/local/lib/python3.13/site-packages')
import shakl, harakat as hk
from scipy.interpolate import CubicSpline
W = '/tmp/eshak_ish/'; OUT = os.path.dirname(D0) + '/'
T = dict(np.load(W + 'tor2.npz'))
DEF = [n for n in hk.B if hk.B[n][3]]; ID = {n: i for i, n in enumerate(DEF)}
st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def lerp_axis(Tb, u): Tb = np.asarray(Tb); i = np.argsort(Tb[:, 2]); return [np.interp(u, Tb[i, 2], Tb[i, k]) for k in (0, 1, 3, 4)]
def pdist(f, u, pts):
    """f-u tekisligida siniq chiziqqacha masofa"""
    d = np.full(len(f), 9.); q = np.stack([f, u], 1)
    for a, b in zip(np.array(pts[:-1]), np.array(pts[1:])): ab = b - a; t = np.clip(((q - a) @ ab) / (ab @ ab), 0, 1); d = np.minimum(d, np.linalg.norm(q - a - t[:, None] * ab, axis=1))
    return d
def weights(p, lab):
    f, s, u = p.T; w = np.zeros((len(p), len(DEF)))
    def put(name, v): w[:, ID[name]] += v
    N_ = np.asarray(shakl.NECK); C = CubicSpline(np.linspace(0, 1, len(N_)), N_[:, :2]); x = np.linspace(0, 1, 200); q = C(x)
    tn = x[((f[:, None] - q[:, 0]) ** 2 + (u[:, None] - q[:, 1]) ** 2).argmin(1)]
    # oldingi oyoq: kurak ustidagi teri ham birga siljiydi
    af, as_, rf, rs = lerp_axis(shakl.FORE, u); rho = np.hypot((f - af) / rf, (s - as_) / rs); inn = st(.02, .11, s)
    d1 = pdist(f, u, [(.42, 1.33), (.60, 1.09), (.45, .92)]); mf = (1 - st(.06, .23, d1)) * inn * (.36 + .64 * (1 - st(1.02, 1.26, u)))
    mf = np.where(u < 1.0, np.maximum(mf, (1 - st(1.15, 2.1, rho)) * (1 - st(.90, 1.0, u))), mf); mf = np.where((u < .835) & (f > .1) & (f < .75), 1., mf); mf = np.where(f < .1, 0, mf)
    # orqa oyoq
    af, as_, rf, rs = lerp_axis(shakl.HIND, u); rho = np.hypot((f - af) / rf, (s - as_) / rs); V = 1 - st(1.00, 1.42, u)
    mh = np.where((f < -.12) & (lab != 6), np.where(u < .86, 1., (1 - st(1.0, 1.9, rho)) * V * st(.0, .08, s)), 0)
    md = np.where(lab == 6, 1., 0.) * (1 - st(1.33, 1.42, u))
    hl = shakl.head_local(p); hx, hs, hv = hl.T; val = (hx + .045) * .89 + (hv - .11) * .45; hd = np.where(f > .80, st(-.045, .055, val), 0) * st(-.245, -.165, hv) * (u > 1.15)
    nk = st(.05, .36, tn + .25 * (f - .55)) * st(.38, .60, f + .30 * (u - 1.35)) * (u > .95); nk = nk * (1 - mf)
    ew = np.where((lab == 2) | shakl.is_ear(p), st(.082, .122, hv), 0); hd = np.where(ew > 0, 1., hd); nk = np.where(ew > 0, 0., nk); mh = np.where(ew > 0, 0., mh)
    tr = np.clip(1 - mf - mh - md, 0, 1) * (1 - nk) * (1 - hd); k = st(-.42, -.10, f); put('kokrak', tr * k); put('tos', tr * (1 - k))
    m = nk * (1 - hd); J = (.34, .62); a = [st(j - .13, j + .13, tn) for j in J]; put('boyin1', m * (1 - a[0])); put('boyin2', m * a[0] * (1 - a[1])); put('boyin3', m * a[0] * a[1])
    vm = np.interp(hx, [.10, .30, .438, .47, .51, .55, .585], [-.040, -.050, -.046, -.050, -.0525, -.052, -.050]); jw = (1 - st(-.010, .004, hv - vm)) * st(.10, .30, hx) * (hd > .5)
    put('jag', hd * jw); put('quloq_L', hd * (1 - jw) * ew); put('bosh', hd * (1 - jw) * (1 - ew))
    e1, e2 = 1 - st(1.15, 1.29, u), 1 - st(.84, 1.02, u); put('dum1', md * (1 - e1)); put('dum2', md * e1 * (1 - e2)); put('dum3', md * e1 * e2)
    def bis(n1, n2):
        q0 = hk.B[n2][1][[0, 2]]; a = q0 - hk.B[n1][1][[0, 2]]; b = hk.B[n2][2][[0, 2]] - q0; d = a / np.linalg.norm(a) + b / np.linalg.norm(b); d /= np.linalg.norm(d); return (f - q0[0]) * d[0] + (u - q0[1]) * d[1]
    for m, ns, hw in ((mf, hk.OLD, (.13, .085, .045, .026, .012)), (mh, hk.ORQA, (.13, .060, .028, .012))):
        ns = [n + 'L' for n in ns]; keep = m
        for i, h in enumerate(hw): a = st(-h, h, bis(ns[i], ns[i + 1])); put(ns[i], keep * (1 - a)); keep = keep * a
        put(ns[-1], keep)
    return w / np.maximum(w.sum(1), 1e-6)[:, None]
def vlab(P, F, lab_f):
    v = np.zeros((len(P), 9)); [np.add.at(v, (F[:, i], lab_f), 1) for i in range(3)]; return v.argmax(1)
from mathutils.bvhtree import BVHTree
P0, F0 = T['v'], T['f']; L0 = vlab(P0, F0, T['lab']); W0 = weights(P0, L0)
def smooth_w(P, F, w, it=3, lam=.5):
    E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1), axis=0); dg = np.zeros(len(P)); np.add.at(dg, E[:, 0], 1); np.add.at(dg, E[:, 1], 1)
    f, s, u = P.T; keep = np.where(u < .11, 1., np.where(u < .80, .80, np.where((u < 1.45) & (f < .75) & (f > -.78), 0., np.where(f > .95, .85, .4))))[:, None]
    for _ in range(it):
        a = np.zeros_like(w); np.add.at(a, E[:, 0], w[E[:, 1]]); np.add.at(a, E[:, 1], w[E[:, 0]]); w = w + (a / np.maximum(dg, 1)[:, None] - w) * lam * (1 - keep)
    return w
W0 = smooth_w(P0, F0, W0, 10); tree = BVHTree.FromPolygons(P0.tolist(), F0.tolist())
def sample_w(P):
    from mathutils.geometry import barycentric_transform
    o = np.zeros((len(P), len(DEF)))
    for i, q in enumerate(P):
        loc, _, j, _ = tree.find_nearest(q.tolist()); t = F0[j]; d = np.linalg.norm(P0[t] - np.array(loc), axis=1); k = 1 / (d + 1e-4) ** 1.5; o[i] = (k / k.sum()) @ W0[t]
    return o
MIR = np.array([ID[n[:-1] + ('R' if n[-1] == 'L' else 'L')] if n[-2:] in ('_L', '_R') else ID[n] for n in DEF])
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = hk.FPS
TO = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1.]])                      # (f,s,u) -> Blender (x=s, y=-f, z=u)
to = lambda v: Vector((float(v[1]), float(-v[0]), float(v[2]))) * shakl.K; tn_ = lambda v: Vector((float(v[1]), float(-v[0]), float(v[2])))
# ---------- skelet ----------
ad = bpy.data.armatures.new('skelet'); ao = bpy.data.objects.new('Eshak', ad); sc.collection.objects.link(ao); bpy.context.view_layer.objects.active = ao; ao.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for n, (o, a, b, d) in hk.B.items():
    e = ad.edit_bones.new(n); e.head = to(a); e.tail = to(b); e.use_deform = d; e.roll = 0
    if d or n == 'ildiz': e.align_roll(Vector((0, -1, 0)) if abs((b - a)[2]) > abs((b - a)[0]) else Vector((0, 0, 1)))
    if o: e.parent = ad.edit_bones[o]
    if n == 'ildiz': e.roll = 0
bpy.ops.object.mode_set(mode='OBJECT')
# ---------- to'rlar ----------
mat = bpy.data.materials.new('eshak'); mat.use_nodes = True; nt = mat.node_tree; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = 1; bs.inputs['Metallic'].default_value = 0; bs.inputs['Specular IOR Level'].default_value = 0
ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(OUT + 'eshak_kulrang.png'); nt.links.new(ti.outputs[0], bs.inputs['Base Color']); mat.use_backface_culling = True
objs = []
for nm, k in (('eshak_yaqin', ''), ('eshak_orta', 'mid_'), ('eshak_uzoq', 'far_')):
    v, f, uv, ur, no = T[k + 'v'], T[k + 'f'], T[k + 'uv'], T[k + 'uvr'], T[k + 'n']; w = W0 if k == '' else sample_w(v)
    mid = v[:, 1] < 1e-5; idx = np.full(len(v), -1); idx[~mid] = len(v) + np.arange((~mid).sum()); idx[mid] = np.nonzero(mid)[0]
    w = w.copy(); w[mid] = (w[mid] + w[mid][:, MIR]) / 2
    V = np.concatenate([v, v[~mid] * [1, -1, 1]]); NN = np.concatenate([no, no[~mid] * [1, -1, 1]]); WW = np.concatenate([w, w[~mid][:, MIR]]); FF = np.concatenate([f, idx[f][:, ::-1]]); UU = np.concatenate([uv, ur[:, ::-1]])
    # 4 tadan ko'p suyak bo'lmasin
    o4 = np.argsort(-WW, axis=1)[:, :4]; M = np.zeros_like(WW); np.put_along_axis(M, o4, np.take_along_axis(WW, o4, 1), 1); M[M < .012] = 0; M /= M.sum(1)[:, None]
    me = bpy.data.meshes.new(nm); me.from_pydata([to(q) for q in V], [], FF.tolist()); me.uv_layers.new(name='uv').uv.foreach_set('vector', UU.reshape(-1).astype(np.float32)); me.shade_smooth()
    bad = me.validate(verbose=False, clean_customdata=False)
    if bad: print(nm, 'tuzatildi, qoldi', len(me.polygons))
    me.normals_split_custom_set_from_vertices([tn_(q) for q in NN]); me.materials.append(mat); o = bpy.data.objects.new(nm, me); sc.collection.objects.link(o)
    for i, n in enumerate(DEF):
        g = o.vertex_groups.new(name=n); 
        for j in np.nonzero(M[:, i])[0]: g.add([int(j)], float(M[j, i]), 'REPLACE')
    o.parent = ao; md = o.modifiers.new('s', 'ARMATURE'); md.object = ao; objs.append(o); print(nm, 'uchburchak', len(FF), 'nuqta', len(V))
np.savez(W + 'w.npz', w=W0)
# ---------- harakatlar ----------
rest = {n: np.array(ad.bones[n].matrix_local) for n in hk.B}; ao.animation_data_create()
for n in hk.B: ao.pose.bones[n].rotation_mode = 'QUATERNION'
def mat4(R, t): m = np.eye(4); m[:3, :3] = R; m[:3, 3] = t; return m
for nm, (NF, fn, loop, spd) in hk.CLIPS.items():
    act = bpy.data.actions.new(nm); ao.animation_data.action = act; lastq = {}; chans = {}
    for i in range(NF + 1):
        P = fn((i / NF) if not (loop and i == NF) else 0.0); G = {}
        for n in hk.ORDER:
            r = rest[n]; Rw = TO @ P.R[n] @ TO.T; G[n] = mat4(Rw @ r[:3, :3], TO @ P.pos[n] * shakl.K); o = hk.B[n][0]
            loc = np.linalg.inv(np.linalg.inv(rest[o]) @ r) @ (np.linalg.inv(G[o]) @ G[n]) if o else np.linalg.inv(r) @ G[n]
            q = Matrix(loc.tolist()).to_quaternion()
            if n in lastq and q.dot(lastq[n]) < 0: q = -q
            lastq[n] = q; chans.setdefault((n, 'rotation_quaternion'), []).append(list(q))
            if n in ('kokrak', 'kurak_L', 'kurak_R'): chans.setdefault((n, 'location'), []).append(loc[:3, 3].tolist())
            if n in P.sc: chans.setdefault((n, 'scale'), []).append([1., P.sc[n], 1.])
    for (n, path), vals in chans.items():
        vals = np.array(vals)
        if np.ptp(vals, axis=0).max() < 2e-4: vals[:, -1] += 3e-4 * np.sin(np.linspace(0, 2 * np.pi, NF + 1))      # doimiy izni Godot o'chirib, oldingi harakat holatini qoldirmasin
        for c in range(vals.shape[1]):
            fc = act.fcurve_ensure_for_datablock(ao, f'pose.bones["{n}"].{path}', index=c, group_name=n) if hasattr(act, 'fcurve_ensure_for_datablock') else act.fcurves.new(f'pose.bones["{n}"].{path}', index=c)
            fc.keyframe_points.add(NF + 1); co = np.stack([np.arange(NF + 1), vals[:, c]], 1).reshape(-1); fc.keyframe_points.foreach_set('co', co.astype(np.float32)); fc.keyframe_points.foreach_set('interpolation', [1] * (NF + 1)); fc.update()
    act.use_fake_user = True; act.frame_range; trk = ao.animation_data.nla_tracks.new(); trk.name = nm + ('-loop' if loop else ''); s_ = trk.strips.new(nm, 0, act); s_.name = trk.name; trk.mute = True
    if hasattr(s_, 'action_slot') and act.slots: s_.action_slot = act.slots[0]
    ao.animation_data.action = None; print(nm, NF, 'kadr', round(NF / hk.FPS, 3), 's', spd, 'm/s')
for b in ao.pose.bones: b.matrix_basis = Matrix.Identity(4)
bpy.ops.wm.save_as_mainfile(filepath=W + 'eshak.blend')
for o in sc.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT + 'eshak.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_def_bones=False, export_yup=True, export_apply=False, export_normals=True, export_tangents=False, export_materials='EXPORT',
    export_image_format='AUTO', export_skins=True, export_influence_nb=4, export_force_sampling=True, export_optimize_animation_size=True, export_extras=False, export_attributes=False, export_vertex_color='NONE')
print('GLB', os.path.getsize(OUT + 'eshak.glb') // 1024, 'KB')
