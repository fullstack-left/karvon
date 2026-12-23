"""Umumiy skelet: 45 suyak, nomlari Godot "SkeletonProfileHumanoid" bilan bir xil. Suyak Y o'qi bo'ylab yotadi."""
import numpy as np

QOL = np.array([0.6428, -0.7660, 0.0])  # tinch holatda qo'l yo'nalishi (50 daraja pastga)
YELKA = np.array([0.183, 1.378, -0.008])
TIRSAK = YELKA + QOL * 0.275
BILAK = TIRSAK + QOL * 0.255
SON, TIZZA, TOPIQ, OYOQUCHI = (np.array(q) for q in ((0.095, 0.92, 0.0), (0.110, 0.505, 0.012), (0.120, 0.095, -0.012), (0.130, 0.028, 0.115)))
BEL = 1.0  # belbog' balandligi
ETAK = {"FrontL": 26, "SideL": 85, "BackL": 150, "FrontR": -26, "SideR": -85, "BackR": -150}  # etak zanjirlari burchagi

_t = [  # nom, ota, boshi, oxiri
    ("Root", None, (0, 0, 0), (0, 0.1, 0)),
    ("Hips", "Root", (0, 0.94, 0), (0, 1.03, 0)),
    ("Spine", "Hips", (0, 1.03, -0.005), (0, 1.15, -0.012)),
    ("Chest", "Spine", (0, 1.15, -0.012), (0, 1.28, -0.016)),
    ("UpperChest", "Chest", (0, 1.28, -0.016), (0, 1.465, -0.012)),
    ("Neck", "UpperChest", (0, 1.465, -0.012), (0, 1.555, 0.012)),
    ("Head", "Neck", (0, 1.555, 0.012), (0, 1.74, 0.012)),
]
for s, k in (("Left", 1), ("Right", -1)):
    m = lambda p: tuple(np.array(p) * (k, 1, 1))
    qol = BILAK + QOL * 0.095
    _t += [
        (s + "Shoulder", "UpperChest", m((0.025, 1.405, 0.0)), m(YELKA)),
        (s + "UpperArm", s + "Shoulder", m(YELKA), m(TIRSAK)),
        (s + "LowerArm", s + "UpperArm", m(TIRSAK), m(BILAK)),
        (s + "Hand", s + "LowerArm", m(BILAK), m(qol)),
        (s + "ThumbProximal", s + "Hand", m((0.538, 0.912, 0.042)), m((0.540, 0.877, 0.064))),
        (s + "ThumbDistal", s + "ThumbProximal", m((0.540, 0.877, 0.064)), m((0.545, 0.850, 0.076))),
        (s + "MiddleProximal", s + "Hand", m((0.598, 0.883, -0.008)), m((0.611, 0.847, -0.013))),
        (s + "MiddleIntermediate", s + "MiddleProximal", m((0.611, 0.847, -0.013)), m((0.622, 0.787, -0.018))),
        (s + "HandItem", s + "Hand", m((0.566, 0.862, 0.002)), None),
        (s + "UpperLeg", "Hips", m(SON), m(TIZZA)),
        (s + "LowerLeg", s + "UpperLeg", m(TIZZA), m(TOPIQ)),
        (s + "Foot", s + "LowerLeg", m(TOPIQ), m(OYOQUCHI)),
        (s + "Toes", s + "Foot", m(OYOQUCHI), m(OYOQUCHI + (0.004, 0.0, 0.07))),
    ]
ETAK_TEPA, ETAK_TIZZA, ETAK_PAST = 0.90, 0.53, 0.20
for n, b in ETAK.items():
    a = np.radians(b)
    d = np.array([np.sin(a), 0, np.cos(a)])
    p = [np.array([d[0] * r, y, d[2] * r * 0.8]) for r, y in ((0.150, ETAK_TEPA), (0.215, ETAK_TIZZA), (0.25, ETAK_PAST))]
    _t += [("Skirt%s1" % n, "Hips", p[0], p[1]), ("Skirt%s2" % n, "Skirt%s1" % n, p[1], p[2])]

NOM = [q[0] for q in _t]
IDX = {n: i for i, n in enumerate(NOM)}
OTA = [IDX[q[1]] if q[1] else -1 for q in _t]
BOSH = np.array([q[2] for q in _t], float)


def _asos(y, zref):
    """Y o'qi y bo'ylab, Z o'qi zref ga yaqin bo'lgan burilish matritsasi."""
    y = y / np.linalg.norm(y)
    x = np.cross(y, zref)
    x /= np.linalg.norm(x)
    return np.c_[x, y, np.cross(x, y)]


R0 = np.zeros((len(NOM), 3, 3))  # tinch holatdagi global burilish
for _i, _q in enumerate(_t):
    if _q[0] == "Root":
        R0[_i] = np.eye(3)
    elif _q[3] is None:  # qo'ldagi buyum: Y = buyum dastasi bo'ylab (oldinga-yuqoriga), Z = barmoq tomonga
        R0[_i] = _asos(np.array([0, 0, 1.0]), np.array([0, -1.0, 0]))
    else:
        z = np.array([0, 1.0, 0]) if ("Foot" in _q[0] or "Toes" in _q[0]) else np.array([0, 0, 1.0])
        R0[_i] = _asos(np.array(_q[3], float) - np.array(_q[2], float), z)

N = len(NOM)
CHAP_ONG = {n: (n.replace("Left", "Right") if n.startswith("Left") else n.replace("Right", "Left") if n.startswith("Right")
                else n[:-2] + {"L": "R", "R": "L"}[n[-2]] + n[-1] if n.startswith("Skirt") else n) for n in NOM}


def mahalliy0():
    """Tinch holatdagi mahalliy burilish va siljish."""
    R, T = np.zeros((N, 3, 3)), np.zeros((N, 3))
    for i, o in enumerate(OTA):
        R[i] = R0[i] if o < 0 else R0[o].T @ R0[i]
        T[i] = BOSH[i] if o < 0 else R0[o].T @ (BOSH[i] - BOSH[o])
    return R, T


RL0, TL0 = mahalliy0()


def fk(D, hips=None, root=None):
    """D[i]: suyakning global burilishi (R_global), to'g'ridan-to'g'ri. Qaytaradi: bo'g'im joylari."""
    P = np.zeros((N, 3))
    for i, o in enumerate(OTA):
        if o < 0:
            P[i] = root if root is not None else BOSH[i]
        elif NOM[i] == "Hips" and hips is not None:
            P[i] = hips
        else:
            P[i] = P[o] + D[o] @ TL0[i]
    return P


def kvat(R):
    """Burilish matritsalari (..,3,3) -> kvaternion (..,4) xyzw."""
    from scipy.spatial.transform import Rotation
    s = R.shape[:-2]
    return Rotation.from_matrix(R.reshape(-1, 3, 3)).as_quat().reshape(*s, 4)
