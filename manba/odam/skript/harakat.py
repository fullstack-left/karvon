"""Harakatlar: Quaternius (CC0) kliplari umumiy skeletga ko'chiriladi, minish/o'tirish/salom qo'lda yozilgan (FK + IK)."""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), "/tmp/odam_py"]
import numpy as np
from scipy import ndimage as nd
from scipy.spatial.transform import Rotation as Ro, Slerp

import skelet as sk

MANBA = os.environ.get("ODAM_SRC", "/tmp/odam_src")
UAL1 = MANBA + "/gltf-universal-animation-library/glTF/AnimationLibrary_Godot_Standard.gltf"
UAL2 = MANBA + "/humanoid-clips/com.humanoid.clips/Models/UAL2_Standard.fbx"
I = sk.IDX
X, Y, Z = np.eye(3)


def _nom1(s):
    m = {"Hips": "DEF-hips", "Spine": "DEF-spine.001", "Chest": "DEF-spine.002", "UpperChest": "DEF-spine.003", "Neck": "DEF-neck", "Head": "DEF-head"}
    for a, b in (("Left", "L"), ("Right", "R")):
        m.update({a + "Shoulder": f"DEF-shoulder.{b}", a + "UpperArm": f"DEF-upper_arm.{b}", a + "LowerArm": f"DEF-forearm.{b}", a + "Hand": f"DEF-hand.{b}",
                  a + "UpperLeg": f"DEF-thigh.{b}", a + "LowerLeg": f"DEF-shin.{b}", a + "Foot": f"DEF-foot.{b}", a + "Toes": f"DEF-toe.{b}",
                  a + "MiddleProximal": f"DEF-f_middle.01.{b}", a + "MiddleIntermediate": f"DEF-f_middle.02.{b}", a + "ThumbProximal": f"DEF-thumb.02.{b}", a + "ThumbDistal": f"DEF-thumb.03.{b}"})
    return m[s] if s in m else None


def _nom2(s):
    m = {"Hips": "pelvis", "Spine": "spine_01", "Chest": "spine_02", "UpperChest": "spine_03", "Neck": "neck_01", "Head": "Head"}
    for a, b in (("Left", "l"), ("Right", "r")):
        m.update({a + "Shoulder": f"clavicle_{b}", a + "UpperArm": f"upperarm_{b}", a + "LowerArm": f"lowerarm_{b}", a + "Hand": f"hand_{b}",
                  a + "UpperLeg": f"thigh_{b}", a + "LowerLeg": f"calf_{b}", a + "Foot": f"foot_{b}", a + "Toes": f"ball_{b}",
                  a + "MiddleProximal": f"middle_01_{b}", a + "MiddleIntermediate": f"middle_02_{b}", a + "ThumbProximal": f"thumb_02_{b}", a + "ThumbDistal": f"thumb_03_{b}"})
    return m[s] if s in m else None


UCH = {"Spine": "Chest", "Chest": "UpperChest", "UpperChest": "Neck", "Neck": "Head"}
for _s in ("Left", "Right"):
    UCH.update({_s + "Shoulder": _s + "UpperArm", _s + "UpperArm": _s + "LowerArm", _s + "LowerArm": _s + "Hand", _s + "Hand": _s + "MiddleProximal",
                _s + "UpperLeg": _s + "LowerLeg", _s + "LowerLeg": _s + "Foot", _s + "Foot": _s + "Toes", _s + "MiddleProximal": _s + "MiddleIntermediate", _s + "ThumbProximal": _s + "ThumbDistal"})
BLB = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)  # Blender (Z yuqori, -Y old) -> glTF (Y yuqori, Z old)


def manba_oqi(kliplar):
    """Kliplarni bir marta o'qib, bo'g'im burilish va joylarini oladi: {nom: (R(k,s,3,3), P(k,s,3))}, R0, P0."""
    import bpy
    out = {}
    for yol, nom_f, qism in ((UAL1, _nom1, "1"), (UAL2, _nom2, "2")):
        kk = [k for k in kliplar if k[0] == qism]
        if not kk:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps = 30
        if yol.endswith("fbx"):
            bpy.ops.import_scene.fbx(filepath=yol)
        else:
            bpy.ops.import_scene.gltf(filepath=yol)
        a = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
        if a.animation_data:
            for t in a.animation_data.nla_tracks:
                t.mute = True
        sn = [n for n in sk.NOM if nom_f(n)]
        M0 = np.array(a.matrix_world)
        BL = BLB if qism == "1" else np.diag([-1.0, 1, -1]) @ BLB  # ikkinchi kutubxona teskari qarab turadi

        def ol():
            R, P = np.zeros((sk.N, 3, 3)), np.zeros((sk.N, 3))
            for n in sn:
                m = np.array(a.matrix_world) @ np.array(a.pose.bones[nom_f(n)].matrix)
                q = m[:3, :3] / np.linalg.norm(m[:3, :3], axis=0)
                R[I[n]], P[I[n]] = BL @ q, BL @ m[:3, 3]
            return R, P
        R0, P0 = np.zeros((sk.N, 3, 3)), np.zeros((sk.N, 3))
        for n in sn:
            m = np.array(a.matrix_world) @ np.array(a.data.bones[nom_f(n)].matrix_local)
            R0[I[n]], P0[I[n]] = BL @ (m[:3, :3] / np.linalg.norm(m[:3, :3], axis=0)), BL @ m[:3, 3]
        for k in [qism + "A_TPose"] + kk:
            ac = [x for x in bpy.data.actions if x.name.split("|")[-1].replace("_Rig", "") == k[1:] or x.name == k[1:]]
            assert ac, (k, [x.name for x in bpy.data.actions][:50])
            a.animation_data_create()
            a.animation_data.action = ac[0]
            if ac[0].slots:
                a.animation_data.action_slot = ac[0].slots[0]
            f0, f1 = ac[0].frame_range
            fr = []
            for f in np.arange(int(round(f0)), int(round(f1)) + 1):
                bpy.context.scene.frame_set(int(f))
                fr.append(ol())
            if k.endswith("A_TPose"):  # boshlang'ich holat: suyaklarning o'zi emas, "A_TPose" klipi (gavda tik turadi)
                R0, P0 = fr[0]
                continue
            out[k] = (np.array([x[0] for x in fr]), np.array([x[1] for x in fr]), R0, P0)
    return out


def _burish(a, b):
    """a yo'nalishni b ga olib boruvchi eng qisqa burilish."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    v, c = np.cross(a, b), a @ b
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c + 1e-9)


def kochir(q):
    """Manba klipini skeletimizga: global burilishlar D (kadr, suyak, 3,3) va hips joyi."""
    R, P, R0, P0 = q
    K = len(R)
    D = np.zeros((K, sk.N, 3, 3))
    A = np.zeros((sk.N, 3, 3))
    for i, n in enumerate(sk.NOM):
        A[i] = np.eye(3)
        if n in UCH and P0[I[UCH[n]]].any() and n not in ("Spine", "Chest", "UpperChest", "Neck", "LeftFoot", "RightFoot"):
            A[i] = _burish(sk.BOSH[I[UCH[n]]] - sk.BOSH[i], P0[I[UCH[n]]] - P0[i])
    for i, n in enumerate(sk.NOM):
        o = sk.OTA[i]
        if not np.any(R0[i]):
            D[:, i] = sk.R0[i] if o < 0 else D[:, o] @ sk.RL0[i]
        else:
            D[:, i] = R[:, i] @ R0[i].T @ A[i] @ sk.R0[i]
    oyoq = (np.linalg.norm(sk.TIZZA - sk.SON) + np.linalg.norm(sk.TOPIQ - sk.TIZZA))
    m = np.linalg.norm(P0[I["LeftLowerLeg"]] - P0[I["LeftUpperLeg"]]) + np.linalg.norm(P0[I["LeftFoot"]] - P0[I["LeftLowerLeg"]])
    k = oyoq / m
    H = (P[:, I["Hips"]] - P0[I["Hips"]]) * k + sk.BOSH[I["Hips"]]
    return D, H, k


def joylar(D, H):
    return np.array([sk.fk(d, h) for d, h in zip(D, H)])


OYOQ_NUQ = [("Foot", (0, 0.0, -0.075)), ("Foot", (0, 0.0, 0.10)), ("Toes", (0, 0.0, 0.18))]  # tovon, panja, uch (tinch joy, x = oyoq)


def taglik(D, P):
    """Har kadrda etik tagining eng past nuqtasi."""
    y = []
    for s, k in (("Left", 1), ("Right", -1)):
        for n, q in OYOQ_NUQ:
            i = I[s + n]
            l = sk.R0[i].T @ (np.array([0.12 * k, q[1], q[2]]) - sk.BOSH[i])
            y.append((P[:, i] + np.einsum("kij,j->ki", D[:, i], l))[:, 1])
    return np.array(y).T


def yerga(D, H, silliq=0):
    """Tanani shunday balandlikka qo'yadi-ki, oyoq yerga tegsin."""
    y = taglik(D, joylar(D, H)).min(1)
    if silliq:
        y = nd.gaussian_filter1d(y, silliq, mode="wrap")
    H = H.copy()
    H[:, 1] -= y
    return D, H


def ulash(D, H, n=8):
    """Halqa choki: oxirgi kadrlar boshiga silliq qo'shiladi. Oxirgi kadr = birinchi kadr."""
    K = len(D)
    D, H = D.copy(), H.copy()
    q = sk.kvat(D)
    for j in range(n + 1):
        t = j / n
        t = t * t * (3 - 2 * t)
        f = K - 1 - n + j
        for i in range(sk.N):
            a, b = q[f, i], q[0, i] if (q[f, i] @ q[0, i]) >= 0 else -q[0, i]
            c = a * (1 - t) + b * t
            D[f, i] = Ro.from_quat(c / np.linalg.norm(c)).as_matrix()
        H[f] = H[f] * (1 - t) + H[0] * t
    return D, H


def mahalliy(D):
    L = np.zeros_like(D)
    for i, o in enumerate(sk.OTA):
        L[:, i] = D[:, i] if o < 0 else np.einsum("kji,kjl->kil", D[:, o], D[:, i])
    return L


def globalga(L):
    D = np.zeros_like(L)
    for i, o in enumerate(sk.OTA):
        D[:, i] = L[:, i] if o < 0 else D[:, o] @ L[:, i]
    return D


# --- etak: oyoqlarni o'rab turuvchi "qobiq"
def etak(D, H, uzun=0.20, usul="qobiq", inert=2.0, halqa=True, siq=None):
    """Etak zanjirlari burilishini oyoqlarga qarab hisoblaydi. usul: 'qobiq' (tik turish) yoki 'minish'/'otirish' (sonni ergashtirish)."""
    P = joylar(D, H)
    K = len(D)
    D = D.copy()
    hi = I["Hips"]
    zanjir, JT = {}, {}
    for n, b in sk.ETAK.items():
        i1, i2 = I[f"Skirt{n}1"], I[f"Skirt{n}2"]
        a = np.radians(b)
        d0 = np.array([np.sin(a), 0, np.cos(a)])
        zanjir[n] = (i1, i2, d0)
    for n, (i1, i2, d0) in zanjir.items():
        s = "Left" if n[-1] == "L" else "Right"
        T = "Right" if s == "Left" else "Left"
        R1, R2 = np.zeros((K, 3, 3)), np.zeros((K, 3, 3))
        w = usul[n[:-1]] if usul != "qobiq" else None
        JT[i1] = np.repeat(sk.TL0[i1][None], K, 0)
        if w is not None and w[0] == "burchak":  # berilgan burchak (yerda yotgan orqa etak)
            for k in range(K):
                h = D[k, hi] @ sk.R0[hi].T
                y_ = h @ d0
                y_[1] = 0
                y_ /= np.linalg.norm(y_)
                yaw = np.c_[np.cross(Y, y_), Y, y_]
                yaw0 = np.c_[np.cross(Y, d0), Y, d0]
                for R, i, t in ((R1, i1, w[1]), (R2, i2, w[2])):
                    v0 = sk.R0[i][:, 1]
                    th0 = np.arctan2(np.hypot(v0[0], v0[2]), -v0[1])
                    R[k] = Ro.from_rotvec(np.cross(np.array([0, -1.0, 0]), y_) * (np.radians(t) - th0)).as_matrix() @ yaw @ yaw0.T @ sk.R0[i]
        elif usul != "qobiq":
            for k in range(K):
                h = D[k, hi] @ sk.R0[hi].T
                # mato son bilan ko'tariladi, lekin son o'z o'qi atrofida burilganda buralmaydi
                a0, b0 = sk.R0[I[s + "UpperLeg"]][:, 1], sk.R0[I[s + "LowerLeg"]][:, 1]
                son = _burish(h @ a0, D[k, I[s + "UpperLeg"]][:, 1]) @ h
                bol = _burish(son @ b0, D[k, I[s + "LowerLeg"]][:, 1]) @ son
                if len(w) == 3:  # (matoga qarab kelganda, undan uzoqlashganda, boldir): oyoq o'zi tomonga matoni itaradi
                    old = (h.T @ D[k, I[s + "UpperLeg"]][:, 1])[2] * (1 if n.startswith("Front") else -1)
                    w_ = (w[1] + (w[0] - w[1]) * float(np.clip((old + 0.12) / 0.40, 0, 1)), w[2])
                else:
                    w_ = w
                # (son ulushi, boldir ulushi); zanjir boshi ham son bilan ko'chadi, son matodan chiqib qolmaydi
                sj = P[k, I[s + "UpperLeg"]]
                p_h = P[k, hi] + h @ (sk.BOSH[i1] - sk.BOSH[hi])
                p_s = sj + son @ (sk.BOSH[i1] - sk.BOSH[I[s + "UpperLeg"]])
                JT[i1][k] = D[k, hi].T @ (p_h * (1 - w_[0]) + p_s * w_[0] - P[k, hi])
                g1 = Slerp([0, 1], Ro.from_matrix([h, son]))(w_[0]).as_matrix()
                g2 = Slerp([0, 1], Ro.from_matrix([g1, bol]))(w_[1]).as_matrix()
                if siq is not None and n.startswith("Back"):  # yotganda orqa etak gavdaga tekis yotadi
                    for g, a in ((g1, 13.0), (g2, 7.0)):
                        o_ = np.cross(g @ d0, g @ np.array([0, -1.0, 0]))
                        g[:] = Ro.from_rotvec(o_ / np.linalg.norm(o_) * np.radians(a * siq[k])).as_matrix() @ g
                R1[k], R2[k] = g1 @ sk.R0[i1], g2 @ sk.R0[i2]
        else:
            B1, KT = np.zeros(K), np.zeros(K)
            B2 = np.zeros(K)
            hb = D[:, hi] @ sk.R0[hi].T
            yon = np.einsum("kij,j->ki", hb, d0)
            yon[:, 1] = 0
            yon /= np.linalg.norm(yon, axis=1, keepdims=True)
            p1 = P[:, i1]
            L1 = np.linalg.norm(sk.BOSH[i2] - sk.BOSH[i1])
            r1 = np.arctan2(np.linalg.norm((sk.BOSH[i2] - sk.BOSH[i1])[[0, 2]]), -(sk.BOSH[i2] - sk.BOSH[i1])[1])
            v2 = {"Front": sk.BOSH[i2] + (0, -0.33, 0)}
            r2 = np.radians(5)
            for k in range(K):
                t1, t2 = r1 * 0.80, r2 * 0.9
                for o in (s, T):
                    kn, an, hp = P[k, I[o + "LowerLeg"]], P[k, I[o + "Foot"]], P[k, I[o + "UpperLeg"]]
                    for q, rad in ((hp * 0.5 + kn * 0.5, 0.086), (kn * 0.75 + hp * 0.25, 0.088), (kn, 0.090), (kn * 0.8 + an * 0.2, 0.084)):
                        t1 = max(t1, _urinma((q - p1[k]) @ yon[k], p1[k, 1] - q[1], rad))
                    B1[k] = t1
                    p2 = p1[k] + (yon[k] * np.sin(t1) + np.array([0, -np.cos(t1), 0])) * L1
                    for u in (0.35, 0.6, 0.8, 1.0):
                        q = kn * (1 - u) + an * u
                        if p2[1] - q[1] > 0.03:
                            t2 = max(t2, _urinma((q - p2) @ yon[k], p2[1] - q[1], 0.070))
                q_ = np.radians(72)
                tc = t1 if t1 < q_ else q_ + (t1 - q_) * 0.30  # son juda baland: etak boshi ham ko'tariladi
                KT[k] = 0.32 * np.sin(max(t1 - tc, 0))
                B1[k], B2[k] = tc, np.clip(t2, -0.35, 1.1)
            m = "wrap" if halqa else "nearest"
            mx = lambda a: np.maximum(nd.gaussian_filter1d(nd.maximum_filter1d(a, 3, mode=m), inert, mode=m), nd.gaussian_filter1d(a, 0.7, mode=m))
            B1, B2, KT = mx(B1), mx(B2), mx(KT)
            JT[i1] += np.einsum("kji,kj->ki", D[:, hi], KT[:, None] * (Y + 0.35 * yon))
            for k in range(K):
                o_ = np.cross(np.array([0, -1.0, 0]), yon[k])
                for R, i, t, r0 in ((R1, i1, B1[k], None), (R2, i2, B2[k], None)):
                    v0 = (sk.BOSH[i2] - sk.BOSH[i1]) if i == i1 else (sk.BOSH[i2] - sk.BOSH[i1]) * 0 + _uch2(i2)
                    th0 = np.arctan2(np.linalg.norm(v0[[0, 2]]), -v0[1])
                    yaw = hb[k].copy()
                    yaw[:, 1] = Y
                    x_ = np.cross(Y, yaw[:, 2]); x_ /= np.linalg.norm(x_)
                    yaw = np.c_[x_, Y, np.cross(x_, Y)]
                    R[k] = Ro.from_rotvec(o_ * (t - th0)).as_matrix() @ yaw @ sk.R0[i]
        D[:, i1], D[:, i2] = R1, R2
    return D, JT


def _urinma(e, dy, rad):
    """Zanjir boshidan oyoq kesimiga (doira) o'tkazilgan urinma burchagi."""
    m = np.hypot(e, dy)
    if m < rad * 1.02:
        return 0.0
    return np.arctan2(e, dy) + np.arcsin(rad / m)


def _uch2(i2):
    return sk.R0[i2][:, 1]


# --- qo'lda yozish uchun IK
def ik(a, l1, l2, nishon, qutb):
    """Ikki bo'g'inli IK: a dan nishonga; qutb - tirsak/tizza tomoni. Qaytaradi: o'rta bo'g'im, oxiri."""
    d = nishon - a
    L = np.clip(np.linalg.norm(d), 1e-3, (l1 + l2) * 0.999)
    d = d / np.linalg.norm(d)
    p = qutb - d * (qutb @ d)
    p /= np.linalg.norm(p)
    c = (l1 ** 2 + L ** 2 - l2 ** 2) / (2 * l1 * L)
    o = a + d * l1 * c + p * l1 * np.sqrt(max(1 - c * c, 0))
    return o, a + d * L


def yonal(i, yon, zref):
    """i suyagini yon bo'ylab, Z o'qi zref tomonga."""
    return sk._asos(np.asarray(yon, float), np.asarray(zref, float))


class Poza:
    """Bir kadr uchun global burilishlar."""

    def __init__(self, hips=None, hr=(0, 0, 0)):
        self.D = np.array(sk.R0)
        self.H = np.array(hips if hips is not None else sk.BOSH[I["Hips"]], float)
        self.L = np.array(sk.RL0)
        self.bur("Hips", hr)

    def bur(self, n, xyz):
        """n suyagini (daraja) dunyo o'qlari bo'ylab qo'shimcha buradi: x = oldinga egilish, y = chapga burilish, z = yonga."""
        r = Ro.from_euler("yxz", (xyz[1], xyz[0], xyz[2]), degrees=True).as_matrix()
        i, o = I[n], sk.OTA[I[n]]
        ota = sk.R0[o]
        self.L[i] = ota.T @ r @ ota @ self.L[i]

    def hisob(self):
        self.D = globalga(self.L[None])[0]
        self.P = sk.fk(self.D, self.H)
        return self

    def qoy(self, n, G):
        """n suyagining global burilishini beradi."""
        self.L[I[n]] = self.D[sk.OTA[I[n]]].T @ G
        self.hisob()

    def qol(self, s, nishon, tirsak, kaft=None, uch=None):
        """Bilakni nishonga olib boradi. tirsak: qutb; uch: panja yo'nalishi; kaft: kaft qaragan tomon."""
        a = self.P[I[s + "UpperArm"]]
        o, e = ik(a, 0.275, 0.255, np.array(nishon, float), np.array(tirsak, float))
        zr = np.cross(o - a, e - o)
        k = 1 if s == "Left" else -1
        z = np.cross(np.cross(o - a, e - o), o - a)  # tirsak ichki tomoni
        z = z if np.linalg.norm(z) > 1e-6 else np.array([0, 0, 1.0])
        self.qoy(s + "UpperArm", yonal(0, o - a, z))
        z2 = np.cross(zr, e - o) if np.linalg.norm(zr) > 1e-6 else z
        uch = np.array(uch if uch is not None else e - o, float)
        if kaft is not None:
            kaft = np.array(kaft, float)
            # tinch holatda kaft tomoni = -(0.766,0.643,0)*k; suyak o'qlarida ifodalaymiz
            kf0 = sk.R0[I[s + "Hand"]].T @ np.array([-0.766 * k, -0.643, 0])
            y = uch / np.linalg.norm(uch)
            kf = kaft - y * (kaft @ y)
            kf /= np.linalg.norm(kf)
            Bq = np.c_[y, kf, np.cross(y, kf)]
            y0 = sk.R0[I[s + "Hand"]].T @ (np.array([sk.QOL[0] * k, sk.QOL[1], 0]))
            B0 = np.c_[y0, kf0, np.cross(y0, kf0)]
            G = Bq @ B0.T
            # bilak burilishining yarmi bilakda
            y1 = (e - o) / np.linalg.norm(e - o)
            f = _burish(y, y1) @ G
            r1 = f @ sk.R0[I[s + "Hand"]].T @ sk.R0[I[s + "LowerArm"]]
            z3 = r1[:, 2] * 0.55 + z2 / np.linalg.norm(z2) * 0.45
            self.qoy(s + "LowerArm", yonal(0, e - o, z3))
            self.qoy(s + "Hand", G)
        else:
            self.qoy(s + "LowerArm", yonal(0, e - o, z2))
        return self

    def oyoq(self, s, nishon, tizza, uch=(0, -0.15, 1)):
        a = self.P[I[s + "UpperLeg"]]
        l1, l2 = np.linalg.norm(sk.TIZZA - sk.SON), np.linalg.norm(sk.TOPIQ - sk.TIZZA)
        o, e = ik(a, l1, l2, np.array(nishon, float), np.array(tizza, float))
        z = np.cross(np.cross(o - a, e - o), o - a)
        self.qoy(s + "UpperLeg", yonal(0, o - a, -z if np.linalg.norm(z) > 1e-6 else Z))
        z2 = np.cross(np.cross(o - a, e - o), e - o)
        self.qoy(s + "LowerLeg", yonal(0, e - o, -z2 if np.linalg.norm(z2) > 1e-6 else Z))
        u = np.array(uch, float)
        u /= np.linalg.norm(u)
        f0 = sk.R0[I[s + "Foot"]]
        k = 1 if s == "Left" else -1
        # tinch holatda oyoq tekisligi: old = (0,0,1), yuqori = Y
        x = np.cross(Y, u); x /= np.linalg.norm(x)
        self.qoy(s + "Foot", np.c_[x, np.cross(u, x), u] @ f0)
        self.L[I[s + "Toes"]] = sk.RL0[I[s + "Toes"]]
        return self.hisob()

    def musht(self, s, k=1.0, bosh=1.0):
        """Barmoqlarni bukish: 0 ochiq, 1 musht."""
        q = 1 if s == "Left" else -1
        for n, a in ((s + "MiddleProximal", 57 * k), (s + "MiddleIntermediate", 60 * k)):
            r = Ro.from_rotvec(np.radians(a) * -Z * q).as_matrix()
            o = sk.OTA[I[n]]
            self.L[I[n]] = sk.R0[o].T @ r @ sk.R0[o] @ sk.RL0[I[n]]
        for n, a in ((s + "ThumbProximal", 22 * bosh), (s + "ThumbDistal", 38 * bosh)):
            r = Ro.from_rotvec(np.radians(a) * (np.array([0.45, -0.55 * q, -0.7 * q]))).as_matrix()
            o = sk.OTA[I[n]]
            self.L[I[n]] = sk.R0[o].T @ r @ sk.R0[o] @ sk.RL0[I[n]]
        return self.hisob()
