"""Skelet, og'irliklar, harakatlar va GLB. Natija: ../tuya.glb, /tmp/tuya_ish/tuya.blend"""
import bpy, sys, os
D0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D0)
import numpy as np, math
from mathutils import Matrix, Vector
sys.path.append('/usr/local/lib/python3.13/site-packages')
import shakl, harakat as hk
from scipy.interpolate import CubicSpline
W = '/tmp/tuya_ish/'; OUT = os.path.dirname(D0) + '/'
T = dict(np.load(W + 'tor2.npz'))
DEF = [n for n in hk.B if hk.B[n][3]]; ID = {n: i for i, n in enumerate(DEF)}
st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def lerp_axis(Tb, u): Tb = np.asarray(Tb); i = np.argsort(Tb[:, 2]); return [np.interp(u, Tb[i, 2], Tb[i, k]) for k in (0, 1, 3, 4)]
def weights(p, lab):
    f, s, u = p.T; n = len(p); w = np.zeros((n, len(DEF)))
    def put(name, v): w[:, ID[name]] += v
    # bo'yin parametri
    N_ = np.asarray(shakl.NECK); C = CubicSpline(np.linspace(0, 1, len(N_)), N_[:, :2]); x = np.linspace(0, 1, 200); q = C(x)
    tn = x[((f[:, None] - q[:, 0]) ** 2 + (u[:, None] - q[:, 1]) ** 2).argmin(1)]
    # a'zolarga tegishlilik
    af, as_, rf, rs = lerp_axis(shakl.FORE, u); rho = np.hypot((f - af) / rf, (s - as_) / rs)
    inn = st(.015, .10, s); V = 1 - st(1.02, 1.58, u); mf = np.where((f > .0) & (f < .80), np.where(u < .78, 1., (1 - st(1.20, 2.5, rho)) * V * inn * (1 - st(.56, .70, f) * (1 - st(1.05, 1.25, u)))), 0); mf = np.where((u < .90) & (f > .1) & (f < .66) & (s > .07), np.maximum(mf, 1 - st(1.6, 2.4, rho)), mf)
    af, as_, rf, rs = lerp_axis(shakl.HIND, u); rho = np.hypot((f - af) / rf, (s - as_) / rs)
    V = 1 - st(.98, 1.46, u); mh = np.where((f < -.15) & (lab != 6), np.where(u < .93, 1., (1 - st(1.1, 2.1, rho)) * V * st(.0, .09, s)), 0)
    md = np.where(lab == 6, st(-.835, -.875, f) if False else 1 - st(1.30, 1.41, u), 0.)
    hd = st(-.03, .09, (f - 1.24) * .55 + (u - 1.83)); hd = np.where((lab == 1) | (lab == 2) | (lab == 3), np.maximum(hd, st(.0, .06, (f - 1.24) * .55 + (u - 1.83))), hd); hd = np.where(f < 1.05, 0, hd)
    nk = st(.06, .27, tn) * st(.44, .62, f + .15 * (1.30 - u)); nk = nk * (1 - mf)
    tr = np.clip(1 - mf - mh - md, 0, 1) * (1 - nk) * (1 - hd)
    k = st(-.30, .10, f); put('kokrak', tr * k); put('tos', tr * (1 - k))
    # bo'yin suyaklari
    m = nk * (1 - hd); J = (.31, .52, .73); a = [st(j - .10, j + .10, tn) for j in J]; put('boyin1', m * (1 - a[0])); put('boyin2', m * a[0] * (1 - a[1])); put('boyin3', m * a[0] * a[1] * (1 - a[2])); put('boyin4', m * a[0] * a[1] * a[2])
    # bosh, jag', quloq
    hl = shakl.head_local(p); hx, hs, hv = hl.T; vm = np.interp(hx, [.05, .222, .27, .33, .40, .50], [-.045, -.047, -.060, -.070, -.076, -.079])
    jw = st(.006, -.008, hv - vm) if False else 1 - st(-.007, .005, hv - vm); jw = jw * st(.05, .22, hx) * (hd > .5) * (hs < .09); ew = np.where(lab == 2, st(.066, .100, hv), 0)
    put('jag', hd * jw); put('quloq_L', hd * (1 - jw) * ew); put('bosh', hd * (1 - jw) * (1 - ew))
    e1 = 1 - st(1.14, 1.24, u); put('dum1', md * (1 - e1)); put('dum2', md * e1)
    def bis(n1, n2):
        a = hk.fu(n1, 2) - hk.fu(n1); b = hk.fu(n2, 2) - hk.fu(n2); d = a / np.linalg.norm(a) + b / np.linalg.norm(b); d /= np.linalg.norm(d); o = hk.fu(n2); return (f - o[0]) * d[0] + (u - o[1]) * d[1]
    for m, ns, hw in ((mf, ('yelka_L', 'bilak_L', 'oldkaft_L', 'oldtovon_L'), (.24, .060, .040)), (mh, ('son_L', 'boldir_L', 'orqakaft_L', 'orqatovon_L'), (.16, .070, .040))):
        a = [st(-h, h, bis(ns[i], ns[i + 1])) for i, h in enumerate(hw)]
        put(ns[0], m * (1 - a[0])); put(ns[1], m * a[0] * (1 - a[1])); put(ns[2], m * a[0] * a[1] * (1 - a[2])); put(ns[3], m * a[0] * a[1] * a[2])
    return w / np.maximum(w.sum(1), 1e-6)[:, None]
def vlab(P, F, lab_f):
    v = np.zeros((len(P), 8)); [np.add.at(v, (F[:, i], lab_f), 1) for i in range(3)]; return v.argmax(1)
from mathutils.bvhtree import BVHTree
P0, F0 = T['v'], T['f']; L0 = vlab(P0, F0, T['lab']); W0 = weights(P0, L0)
def smooth_w(P, F, w, it=3, lam=.5):
    E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1), axis=0); dg = np.zeros(len(P)); np.add.at(dg, E[:, 0], 1); np.add.at(dg, E[:, 1], 1)
    f, s, u = P.T; keep = np.where(u < .75, .86, np.where((u < 1.45) & (f < .8) & (f > -.8), 0., np.where(f > 1.2, .85, .5)))[:, None]
    for _ in range(it):
        a = np.zeros_like(w); np.add.at(a, E[:, 0], w[E[:, 1]]); np.add.at(a, E[:, 1], w[E[:, 0]]); w = w + (a / np.maximum(dg, 1)[:, None] - w) * lam * (1 - keep)
    return w
W0 = smooth_w(P0, F0, W0, 14); tree = BVHTree.FromPolygons(P0.tolist(), F0.tolist())
def sample_w(P):
    from mathutils.geometry import barycentric_transform
    o = np.zeros((len(P), len(DEF)))
    for i, q in enumerate(P):
        loc, _, j, _ = tree.find_nearest(q.tolist()); t = F0[j]; d = np.linalg.norm(P0[t] - np.array(loc), axis=1); k = 1 / (d + 1e-4) ** 1.5; o[i] = (k / k.sum()) @ W0[t]
    return o
MIR = np.array([ID[n[:-1] + ('R' if n[-1] == 'L' else 'L')] if n[-2:] in ('_L', '_R') else ID[n] for n in DEF])
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = hk.FPS
TO = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1.]])                      # (f,s,u) -> Blender (x=s, y=-f, z=u)
to = lambda v: Vector((float(v[1]), float(-v[0]), float(v[2])))
# ---------- skelet ----------
ad = bpy.data.armatures.new('skelet'); ao = bpy.data.objects.new('Tuya', ad); sc.collection.objects.link(ao); bpy.context.view_layer.objects.active = ao; ao.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for n, (o, a, b, d) in hk.B.items():
    e = ad.edit_bones.new(n); e.head = to(a); e.tail = to(b); e.use_deform = d; e.roll = 0
    if d or n == 'ildiz': e.align_roll(Vector((0, -1, 0)) if abs((b - a)[2]) > abs((b - a)[0]) else Vector((0, 0, 1)))
    if o: e.parent = ad.edit_bones[o]
    if n == 'ildiz': e.roll = 0
bpy.ops.object.mode_set(mode='OBJECT')
# ---------- to'rlar ----------
mat = bpy.data.materials.new('tuya'); mat.use_nodes = True; nt = mat.node_tree; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = 1; bs.inputs['Metallic'].default_value = 0; bs.inputs['Specular IOR Level'].default_value = 0
ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(OUT + 'tuya_oddiy.png'); nt.links.new(ti.outputs[0], bs.inputs['Base Color']); mat.use_backface_culling = True
objs = []
for nm, k in (('tuya_yaqin', ''), ('tuya_orta', 'mid_'), ('tuya_uzoq', 'far_')):
    v, f, uv, no = T[k + 'v'], T[k + 'f'], T[k + 'uv'], T[k + 'n']; w = W0 if k == '' else sample_w(v)
    mid = v[:, 1] < 1e-5; idx = np.full(len(v), -1); idx[~mid] = len(v) + np.arange((~mid).sum()); idx[mid] = np.nonzero(mid)[0]
    w = w.copy(); w[mid] = (w[mid] + w[mid][:, MIR]) / 2
    V = np.concatenate([v, v[~mid] * [1, -1, 1]]); NN = np.concatenate([no, no[~mid] * [1, -1, 1]]); WW = np.concatenate([w, w[~mid][:, MIR]]); FF = np.concatenate([f, idx[f][:, ::-1]]); UU = np.concatenate([uv, uv[:, ::-1]])
    # 4 tadan ko'p suyak bo'lmasin
    o4 = np.argsort(-WW, axis=1)[:, :4]; M = np.zeros_like(WW); np.put_along_axis(M, o4, np.take_along_axis(WW, o4, 1), 1); M[M < .012] = 0; M /= M.sum(1)[:, None]
    me = bpy.data.meshes.new(nm); me.from_pydata([to(q) for q in V], [], FF.tolist()); me.uv_layers.new(name='uv').uv.foreach_set('vector', UU.reshape(-1).astype(np.float32)); me.shade_smooth()
    bad = me.validate(verbose=False, clean_customdata=False)
    if bad: print(nm, 'tuzatildi, qoldi', len(me.polygons))
    me.normals_split_custom_set_from_vertices([to(q) for q in NN]); me.materials.append(mat); o = bpy.data.objects.new(nm, me); sc.collection.objects.link(o)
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
        P = fn((i / NF) if not (loop and i == NF) else 0.0); P.fk(); G = {}
        for n in hk.ORDER:
            r = rest[n]; Rw = TO @ P.R[n] @ TO.T; G[n] = mat4(Rw @ r[:3, :3], TO @ P.pos[n]); o = hk.B[n][0]
            loc = np.linalg.inv(np.linalg.inv(rest[o]) @ r) @ (np.linalg.inv(G[o]) @ G[n]) if o else np.linalg.inv(r) @ G[n]
            q = Matrix(loc.tolist()).to_quaternion()
            if n in lastq and q.dot(lastq[n]) < 0: q = -q
            lastq[n] = q; chans.setdefault((n, 'rotation_quaternion'), []).append(list(q))
            if n in ('tos', 'yelka_L', 'yelka_R'): chans.setdefault((n, 'location'), []).append(loc[:3, 3].tolist())
    for (n, path), vals in chans.items():
        vals = np.array(vals)
        for c in range(vals.shape[1]):
            fc = act.fcurve_ensure_for_datablock(ao, f'pose.bones["{n}"].{path}', index=c, group_name=n) if hasattr(act, 'fcurve_ensure_for_datablock') else act.fcurves.new(f'pose.bones["{n}"].{path}', index=c)
            fc.keyframe_points.add(NF + 1); co = np.stack([np.arange(NF + 1), vals[:, c]], 1).reshape(-1); fc.keyframe_points.foreach_set('co', co.astype(np.float32)); fc.keyframe_points.foreach_set('interpolation', [1] * (NF + 1)); fc.update()
    act.use_fake_user = True; act.frame_range; trk = ao.animation_data.nla_tracks.new(); trk.name = nm + ('-loop' if loop else ''); s_ = trk.strips.new(nm, 0, act); s_.name = trk.name; trk.mute = True
    if hasattr(s_, 'action_slot') and act.slots: s_.action_slot = act.slots[0]
    ao.animation_data.action = None; print(nm, NF, 'kadr', round(NF / hk.FPS, 3), 's', spd, 'm/s')
for b in ao.pose.bones: b.matrix_basis = Matrix.Identity(4)
bpy.ops.wm.save_as_mainfile(filepath=W + 'tuya.blend')
for o in sc.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT + 'tuya.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_def_bones=False, export_yup=True, export_apply=False, export_normals=True, export_tangents=False, export_materials='EXPORT',
    export_image_format='AUTO', export_skins=True, export_influence_nb=4, export_force_sampling=True, export_optimize_animation_size=True, export_extras=False, export_attributes=False, export_vertex_color='NONE')
print('GLB', os.path.getsize(OUT + 'tuya.glb') // 1024, 'KB')
