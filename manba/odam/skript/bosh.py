"""Bosh, bo'yin, qo'l panjasi: MakeHuman to'ridan, soddalashtirilib. Yuz bo'yog'i - o'z rasmimiz."""
import numpy as np
from scipy.spatial import cKDTree

import asos
import skelet as sk
from raster import normal, uchburchak

BOSH_M = 1.075
MARKAZ = np.array([0, 0.72, 0.047])
JOY = np.array([0, 1.570, 0.030])


def _guruhlar():
    if "bosh_yuz" in asos._kesh:
        return asos._kesh["bosh_yuz"]
    v, F, VT, FT, G = asos.obj()
    r = asos.tana(irq=(0.45, 0.55, 0))
    bosh, boyin, qol = [], [], []
    for i, f in enumerate(F):
        if G[i] != "body":
            continue
        u, p = VT[FT[i]], r[f]
        if u[:, 0].min() > 0.63 and u[:, 1].min() > 0.145 and abs(p[:, 0]).max() < 0.1 and p[:, 1].min() > 0.6:
            bosh.append(i)
        elif u[:, 1].min() > 0.85 and p[:, 1].min() > (0.548 if p[:, 2].min() > 0.03 else 0.578) and abs(p[:, 0]).max() < 0.085:
            boyin.append(i)
        elif p[:, 0].min() > 0.2 and p[:, 1].min() > 0 and 0.36 < u[:, 0].min() and u[:, 1].max() < 0.2 and u[:, 0].max() < 0.77:
            qol.append(i)
    asos._kesh["bosh_yuz"] = (r, np.array(bosh), np.array(boyin), np.array(qol))
    return asos._kesh["bosh_yuz"]


def soqol_niqob(q, tur=None):
    """q: andoza yuzdagi joy (sm). Soqol-mo'ylov maydoni 0..1.
    tur: yonoq (chiziq balandligi, sm), bakan (0..1), moylov (qalinlik), moylov_uz (uch uzunligi, sm), iyak (faqat iyak: x chegarasi), past (bo'yin chegarasi)."""
    from tor import egri, zina
    t = dict(yonoq=0.0, bakan=1.0, moylov=1.0, moylov_uz=0.0, iyak=9.0, past=0.0)
    t.update(tur or {})
    x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
    chiz = egri(x, (0, 68.4), (2.4, 69.3), (3.4, 68.6), (4.6, 68.7), (5.6, 70.6), (6.2, 74.5), (7, 76.5)) + t["yonoq"] * zina(2.6, 3.6, x)
    m = zina(0.9, -0.7, y - chiz) * zina(63.4 + t["past"], 65.0 + t["past"], y) * zina(3.2, 5.4, z)
    m = m * (1 - (1 - t["bakan"]) * zina(4.6, 5.8, x) * zina(69.0, 71.0, y)) * zina(t["iyak"] + 0.6, t["iyak"] - 0.4, x)
    k, u = t["moylov"], t["moylov_uz"]
    my = egri(x, (0, 71.05), (1.4, 70.85), (2.4, 70.2), (3.0, 69.2 + 0.4 * (u > 0)), (3.3 + u, 68.4 + 0.3 * (u > 0)), (3.4 + u * 2, 66.6))
    me = egri(x, (0, 0.22), (0.5, 0.40), (1.6, 0.52), (2.6, 0.42), (3.3 + u, 0.45 if u == 0 else 0.22), (3.4 + u * 2, 0.1)) * k
    mo = zina(0.28, -0.22, np.abs(y - my) - me) * zina(3.6 + u, 3.0 + u, x) * zina(8, 10, z)
    m = np.maximum(m, mo * min(k, 1.0))  # mo'ylov
    lab = np.hypot(x / 2.35, (y - 69.5) / (1.02 - 0.10 * (k > 1.2)))
    qul = zina(6.75, 7.05, x) * (y < 78.6) * (y > 71.2) * (z < 5.5)
    return m * zina(0.90, 1.06, lab) * (1 - qul)


def bosh_baland(cfg, soqol=0.0, soqol_past=0.0, masshtab=1.0, tur=None):
    """Zich bosh + bo'yin: lug'at (P skelet fazosida, Q andoza sm, uchburchak, UV, orol)."""
    r, bosh, boyin, _ = _guruhlar()
    _, F, VT, FT, _ = asos.obj()
    v = asos.tana(**cfg)
    for t, k in zip(("asian", "caucasian"), cfg.get("irq", (0.5, 0.5, 0))):  # lablar to'liq yopilsin
        i, d = asos.target(f"expression/units/{t}/mouth-open")
        v[i] -= d * k * 0.032
    n = normal(v, uchburchak([F[i] for i in np.concatenate([bosh, boyin])]))
    q = r * 100
    if soqol:
        m = soqol_niqob(q, tur)
        v = v + n * (m * soqol)[:, None] + np.array([0, -1, 0.15]) * (m * soqol_past * np.clip((69 - q[:, 1]) / 4, 0, 1))[:, None]
    mk = asos.bogim(v, "head") - asos.bogim(r, "head") + MARKAZ  # bo'yi har xil: bosh bo'g'imi bir joyga tushsin
    P = (v - mk) * BOSH_M * masshtab + JOY
    k = np.clip((JOY[1] - 0.07 - P[:, 1]) / 0.10, 0, 1)  # bo'yin pastga qarab tana markaziga
    P[:, 2] -= k * 0.012
    fazo = lambda a: (np.asarray(a) - mk) * BOSH_M * masshtab + JOY
    ids = np.unique(np.concatenate([F[i] for i in bosh]))
    yaq = lambda *j: P[ids[np.linalg.norm(q[ids] - np.array(j), axis=1).argmin()]]
    ogiz = dict(orta=(yaq(0, 70.0, 15.2) + yaq(0, 69.0, 15.0)) / 2, burchak=yaq(2.35, 69.55, 13.0))
    return dict(P=P, Q=q, F=F, VT=VT, FT=FT, bosh=bosh, boyin=boyin, v=v, mk=mk, fazo=fazo, ogiz=ogiz, irq=cfg.get("irq", (0.5, 0.5, 0)), k=BOSH_M * masshtab)


SHAKL = {  # yuz harakati: MakeHuman "expression/units" (CC0) yig'indisi
    "kiprik": {"eye-left-closure": 1.0, "eye-right-closure": 1.0},
    "ogiz": {"mouth-open": 0.34},
    "jilmay": {"mouth-corner-puller": 0.85, "eye-left-slit": 0.22, "eye-right-slit": 0.22, "mouth-part-later": 0.0},
    "qovoq": {"eyebrows-left-down": 0.9, "eyebrows-right-down": 0.9, "eye-left-slit": 0.15, "eye-right-slit": 0.15},
}


def shakllar(B):
    """{nom: f(P, N, soqol) -> (dP, dN)}: zich boshdagi siljishni istalgan nuqtalarga ko'chiradi."""
    F = B["F"]
    tz = uchburchak([F[i] for i in np.concatenate([B["bosh"], B["boyin"]])])
    ids = np.unique(tz)
    n0 = normal(B["P"], tz)
    dar = cKDTree(B["P"][ids])
    r = {}
    for nom, qism in SHAKL.items():
        d = np.zeros_like(B["P"])
        for t, k in qism.items():
            for irq, w in zip(("asian", "caucasian"), B["irq"]):
                if k * w:
                    i, x = asos.target(f"expression/units/{irq}/{t}")
                    d[i] += x * k * w * B["k"]
        n1 = normal(B["P"] + d, tz)

        def f(P, N, soqol=False, d=d, n1=n1):
            m, i = dar.query(P, k=10 if soqol else 5)
            i = ids[i]
            w = 1 / (m ** 2 + (1e-4 if soqol else 1e-7))
            if not soqol:
                w = w * np.maximum((n0[i] * N[:, None]).sum(2), 0.02) ** 2
            w = (w / w.sum(1, keepdims=True))[..., None]
            dP = (d[i] * w).sum(1)
            dN = np.zeros_like(P) if soqol else ((n1[i] - n0[i]) * w).sum(1)
            dP[np.linalg.norm(dP, axis=1) < 1e-5] = 0
            return dP, dN
        r[nom] = f
    return r


def barmoq_buk(v, faces):
    """Barmoqlarni tabiiy bo'sh holatga keltiradi: sal bukilgan, bir-biriga yaqin (MakeHuman fazosida)."""
    from scipy.spatial.transform import Rotation as Ro
    j = lambda n: asos.bogim(v, n)
    jad = asos.vazn_jadvali()
    bil, b3 = j("l-hand"), j("l-finger-3-1")
    y = (b3 - bil) / np.linalg.norm(b3 - bil)
    z = j("l-finger-2-1") - j("l-finger-5-1")
    z -= y * (z @ y)
    z /= np.linalg.norm(z)
    kaft = np.cross(y, z)
    orta = j("l-finger-3-2") - b3
    orta /= np.linalg.norm(orta)
    o = v.copy()
    d = np.zeros_like(v)
    for f, nom, bur, yig in ((2, "index", (9, 17, 13), 0.65), (3, "middle", (12, 21, 15), 0), (4, "ring", (14, 23, 15), 0.65), (5, "pinky", (13, 20, 13), 0.65)):
        p = [j(f"l-finger-{f}-{k}") for k in (1, 2, 3)]
        a = p[1] - p[0]
        a /= np.linalg.norm(a)
        b = orta - kaft * (orta @ kaft)
        c = a - kaft * (a @ kaft)
        b, c = b / np.linalg.norm(b), c / np.linalg.norm(c)
        yon = np.arcsin(np.clip(np.cross(c, b) @ kaft, -1, 1)) * yig
        o_ = np.cross(a, kaft)
        o_ /= np.linalg.norm(o_)
        M, t = Ro.from_rotvec(kaft * yon).as_matrix() @ Ro.from_rotvec(o_ * np.radians(bur[0])).as_matrix(), p[0]
        T = [(M, p[0] - M @ p[0])]
        for k in (1, 2):
            R = Ro.from_rotvec(o_ * np.radians(bur[k])).as_matrix()
            M0, t0 = T[-1]
            T.append((M0 @ R, M0 @ (p[k] - R @ p[k]) + t0))
        for k, (M, t) in enumerate(T):
            i, w = jad[f"{nom}_0{k + 1}_l"]
            d[i] += w[:, None] * (v[i] @ M.T + t - v[i])
    return o + d




def kamaytir(P, yuz, uv, nishon, muhim, simm=True):
    """Blender "Decimate" bilan soddalashtirish. muhim: 0..1 (1 = saqla). Qaytaradi P, UV, F (UV bo'yicha ajratilgan)."""
    import bpy
    ids, inv = np.unique(np.concatenate(yuz), return_inverse=True)
    me = bpy.data.meshes.new("t")
    me.from_pydata(P[ids].tolist(), [], inv.reshape(-1, 4).tolist())
    l = me.uv_layers.new(name="u")
    l.data.foreach_set("uv", np.concatenate(uv).astype("f4").ravel())
    o = bpy.data.objects.new("t", me)
    bpy.context.scene.collection.objects.link(o)
    g = o.vertex_groups.new(name="m")
    for i, w in enumerate(muhim[ids]):
        g.add([i], float(w), "REPLACE")
    jami = len(yuz) * 2
    m = o.modifiers.new("d", "DECIMATE")
    m.ratio = nishon / jami
    m.use_collapse_triangulate = True
    m.vertex_group, m.vertex_group_factor, m.invert_vertex_group = "m", 1.0, True
    if simm:
        m.use_symmetry, m.symmetry_axis = True, "X"
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    t = e.to_mesh()
    t.calc_loop_triangles()
    nv = len(t.vertices)
    co = np.empty(nv * 3, "f4")
    t.vertices.foreach_get("co", co)
    lt = np.empty(len(t.loop_triangles) * 3, "i4")
    t.loop_triangles.foreach_get("loops", lt)
    lv = np.empty(len(t.loops), "i4")
    t.loops.foreach_get("vertex_index", lv)
    u = np.empty(len(t.loops) * 2, "f4")
    t.uv_layers[0].data.foreach_get("uv", u)
    u = u.reshape(-1, 2)
    kal = np.c_[lv[lt], np.round(u[lt] * 4096).astype(int)]
    _, i0, inv = np.unique(kal, axis=0, return_index=True, return_inverse=True)
    r = co.reshape(-1, 3)[lv[lt[i0]]].astype(float), u[lt[i0]].astype(float), inv.reshape(-1, 3)
    e.to_mesh_clear()
    bpy.data.objects.remove(o)
    return r


def bosh_past(B, nishon=1500, kesim=None):
    """Kam uchburchakli bosh. kesim: bosh kiyimi ostini olib tashlash uchun f(Q)->bool (True = olib tashla)."""
    F, FT, VT, Q, P = B["F"], B["FT"], B["VT"], B["Q"], B["P"]
    i = np.concatenate([B["bosh"], B["boyin"]])
    if kesim is not None:
        i = np.array([k for k in i if not kesim(Q[F[k]]).all()])
    x, y, z = np.abs(Q[:, 0]), Q[:, 1], Q[:, 2]
    e = np.exp(-(((x - 3.1) / 1.9) ** 2 + ((y - 76.8) / 1.5) ** 2)) * (z > 6)
    b = np.exp(-((x / 2.4) ** 2 + ((y - 73) / 2.6) ** 2)) * (z > 8) * 0.8
    l = np.exp(-((x / 3.0) ** 2 + ((y - 69.5) / 1.6) ** 2)) * (z > 6) * 0.9
    old = 0.35 * (z > 5) * (y > 64)
    m = np.clip(np.maximum.reduce([e, b, l, old]) + 0.06, 0, 1)
    P2, uv, T = kamaytir(P, [F[k] for k in i], [VT[FT[k]] for k in i], nishon, m)
    # silliq normal: zich boshdan
    tz = uchburchak([F[k] for k in np.concatenate([B["bosh"], B["boyin"]])])
    n = normal(P, tz)
    ids = np.unique(tz)
    N = n[ids][cKDTree(P[ids]).query(P2)[1]]
    return P2, N, uv, T


def bosh_vazn(P):
    from tor import tana_vazn, zina
    W = tana_vazn(P, False)
    t = zina(1.505, 1.555, P[:, 1] + 0.35 * np.clip(P[:, 2] - 0.02, -0.05, 0.1))
    n = zina(1.455, 1.50, P[:, 1] + 0.2 * P[:, 2])
    W *= 0
    W[:, sk.IDX["Head"]] = t
    W[:, sk.IDX["Neck"]] = (1 - t) * n
    W[:, sk.IDX["UpperChest"]] = (1 - t) * (1 - n)
    return W


def qol(cfg, nishon=330, masshtab=1.05):
    """Chap panja: MakeHuman qo'li skeletimiz bilagiga moslab buriladi. Vazn - tayyor jadvaldan yig'iladi."""
    r, _, _, yq = _guruhlar()
    _, F, VT, FT, _ = asos.obj()
    v = asos.tana(**{k: x for k, x in cfg.items() if k != "yuz"})
    j = lambda n: asos.bogim(v, n)
    bil, b3, b2, b5 = j("l-hand"), j("l-finger-3-1"), j("l-finger-2-1"), j("l-finger-5-1")
    y = b3 - bil
    y /= np.linalg.norm(y)
    z = b2 - b5  # bosh barmoq tomoni
    z -= y * (z @ y)
    z /= np.linalg.norm(z)
    A = np.c_[np.cross(y, z), y, z]
    y2 = sk.QOL
    z2 = np.array([0, 0, 1.0])
    B_ = np.c_[np.cross(y2, z2), y2, z2]
    R = B_ @ A.T
    P0 = (v - bil) @ R.T * masshtab + sk.BILAK
    P = (barmoq_buk(v, yq) - bil) @ R.T * masshtab + sk.BILAK
    ids = np.unique(np.concatenate([F[i] for i in yq]))
    muh = np.full(len(P), 0.3)
    P2, uv, T = kamaytir(P, [F[i] for i in yq], [VT[FT[i]] for i in yq], nishon, muh, False)
    tz = uchburchak([F[i] for i in yq])
    N = normal(P, tz)[ids][cKDTree(P[ids]).query(P2)[1]]
    jad = asos.vazn_jadvali()
    W = np.zeros((len(P), sk.N))
    yig = {"hand_l": "LeftHand", "lowerarm_l": "LeftLowerArm", "thumb_01_l": "LeftHand", "thumb_02_l": "LeftThumbProximal", "thumb_03_l": "LeftThumbDistal"}
    for f in ("index", "middle", "ring", "pinky"):
        yig.update({f + "_01_l": "LeftMiddleProximal", f + "_02_l": "LeftMiddleIntermediate", f + "_03_l": "LeftMiddleIntermediate"})
    for a, b in yig.items():
        i, w = jad[a]
        W[i, sk.IDX[b]] += w
    W[W.sum(1) == 0, sk.IDX["LeftHand"]] = 1
    W2 = W[ids][cKDTree(P[ids]).query(P2, k=2)[1]].mean(1)
    J = {k: (j(n) - bil) @ R.T * masshtab + sk.BILAK for k, n in (("bosh1", "l-finger-1-1"), ("bosh2", "l-finger-1-2"), ("bosh3", "l-finger-1-3"), ("orta1", "l-finger-3-1"), ("orta2", "l-finger-3-2"), ("orta3", "l-finger-3-3"), ("orta4", "l-finger-3-4"), ("k1", "l-finger-5-1"))}
    # to'rt barmoq bitta chiziq bo'ylab bukiladi: aks holda musht qiyshayadi
    from tor import zina
    d = J["orta4"] - J["orta1"]
    d /= np.linalg.norm(d)
    s = ((P0 - J["orta1"]) @ d)[ids][cKDTree(P[ids]).query(P2)[1]]  # bukilmagan holatdagi masofa: chiziq suyak bo'g'imiga tushadi
    bosh_ = W2[:, sk.IDX["LeftThumbProximal"]] + W2[:, sk.IDX["LeftThumbDistal"]]
    a, b = zina(-0.013, 0.007, s), zina(0.034, 0.048, s)
    jw = np.zeros((len(P), 2))  # jimjiloq va nomsiz barmoq kaltaroq: kamroq bukiladi, aks holda kaftdan o'tib ketadi
    for k, f in enumerate(("pinky", "ring")):
        for n in (1, 2, 3):
            i, w = jad[f"{f}_0{n}_l"]
            jw[i, k] += w
    jw = jw[ids][cKDTree(P[ids]).query(P2)[1]]
    a, b = a * (1 - 0.30 * jw[:, 0] - 0.06 * jw[:, 1]), b * (1 - 0.12 * jw[:, 0])
    m = bosh_ < 0.35
    P2 = P2 + N * (0.0014 * a * m)[:, None]  # barmoqlar sal yo'g'onroq (uzoqdan o'qilsin)
    W2[m] = 0
    W2[m, sk.IDX["LeftHand"]] = 1 - a[m]
    W2[m, sk.IDX["LeftMiddleProximal"]] = a[m] * (1 - b[m])
    W2[m, sk.IDX["LeftMiddleIntermediate"]] = a[m] * b[m]
    # uzuk joyi: nomsiz barmoqning birinchi bo'g'imi (bukilgan holatda)
    i1, i2 = (jad[f"ring_0{k}_l"] for k in (1, 2))
    m1, m2 = (np.average(P[i], axis=0, weights=np.clip(w - 0.6, 0, 1) + 1e-6) for i, w in (i1, i2))
    return dict(P=P, F=F, VT=VT, FT=FT, yuz=yq, past=(P2, N, uv, T, W2), J=J, Pn=normal(P, tz), uzuk=(m1, m2))
