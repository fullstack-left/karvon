"""Har klipda to'rning eng past nuqtasi (yerga botish) va halqa choki (birinchi = oxirgi kadr) tekshiruvi."""
import json
import os
import struct
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), "/tmp/odam_py"]
import numpy as np
from scipy.spatial.transform import Rotation as Ro

import kliplar
import skelet as sk


def tor(yol):
    b = open(yol, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j, d = json.loads(b[20:20 + n]), b[28 + n:]
    out = []
    for m in j["meshes"]:
        a = m["primitives"][0]["attributes"]
        def ol(k, t, c):
            v = j["bufferViews"][j["accessors"][a[k]]["bufferView"]]
            return np.frombuffer(d, t, j["accessors"][a[k]]["count"] * c, v["byteOffset"]).reshape(-1, c)
        out.append((ol("POSITION", "f4", 3), ol("JOINTS_0", "u1", 4), ol("WEIGHTS_0", "f4", 4)))
    return out[0]


def teri(T, Q, H, JT, k):
    P, J, W = T
    R, X = np.zeros((sk.N, 3, 3)), np.zeros((sk.N, 3))
    L = Ro.from_quat(Q[k]).as_matrix()
    for i, o in enumerate(sk.OTA):
        t = H[k] if sk.NOM[i] == "Hips" else JT[i][k] if i in JT else sk.TL0[i]
        R[i], X[i] = (L[i], t) if o < 0 else (R[o] @ L[i], X[o] + R[o] @ t)
    M = R @ np.transpose(sk.R0, (0, 2, 1))
    B = X - np.einsum("ijk,ik->ij", M, sk.BOSH)
    return np.einsum("vk,vkij,vj->vi", W, M[J], P) + np.einsum("vk,vki->vi", W, B[J])


if __name__ == "__main__":
    papka = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/glb/"
    K, _ = kliplar.hammasi()
    for n in ("karvonboshi", "savdogar", "ayol"):
        T = tor(papka + n + ".glb")
        for nom, Q, H, JT in K:
            y = [teri(T, Q, H, JT, k)[:, 1].min() for k in range(0, len(Q), 4)]
            chok = np.abs(Q[0] - Q[-1]).max() if "loop" in nom else 0
            print(f"{n:12s} {nom:20s} eng past {min(y):+.3f} .. {max(y):+.3f}  chok {chok:.4f}")
