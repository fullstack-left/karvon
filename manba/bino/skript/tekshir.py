"""Teshik va teskari yuzalarni topadi: tashqaridan otilgan nur birinchi bo'lib yuzaning orqasiga tegsa, o'yinda
o'sha joydan ichkari ko'rinadi. /tmp/bv/bin/python tekshir.py [nom ...]"""
import glob
import json
import os
import struct
import sys

import bpy  # noqa: F401
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

UY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
nomlar = sys.argv[1:] or sorted(os.path.basename(f)[:-4] for f in glob.glob(UY + "/glb/*.glb"))
r = np.random.default_rng(1)
for nom in nomlar:
    d = open(f"{UY}/glb/{nom}.glb", "rb").read()
    n = struct.unpack("<I", d[12:16])[0]
    j, b = json.loads(d[20:20 + n]), d[28 + n:]
    T = []
    for p in j["meshes"][0]["primitives"]:
        def a(i, t, c):
            q = j["accessors"][i]
            return np.frombuffer(b, t, q["count"] * c, j["bufferViews"][q["bufferView"]]["byteOffset"])
        P = a(p["attributes"]["POSITION"], "<f4", 3).reshape(-1, 3)
        T.append(P[a(p["indices"], "<u2", 1)].reshape(-1, 3))
    V = np.concatenate(T)
    bvh = BVHTree.FromPolygons([tuple(v) for v in V], [(i, i + 1, i + 2) for i in range(0, len(V), 3)])
    lo, hi = V.min(0), V.max(0)
    lo[1] = max(lo[1], 0.05)
    R = np.linalg.norm(hi - lo)
    teg = orqa = 0
    joy = []
    for k in range(6000):
        q = r.uniform(lo, hi)
        a_ = r.uniform(0, 2 * np.pi)
        y = r.uniform(0.02, .5) if k % 3 else r.uniform(.5, 1.2)
        o = np.array([np.cos(a_), y, np.sin(a_)])
        o = q + o / np.linalg.norm(o) * R * 1.2
        v = (q - o) / np.linalg.norm(q - o)
        h = bvh.ray_cast(Vector(o), Vector(v))
        if h[0] is None or h[0].y < 0:
            continue
        teg += 1
        if h[1].dot(Vector(v)) > 1e-4:
            orqa += 1
            joy.append(tuple(round(c, 1) for c in h[0]))
    f = 100 * orqa / max(teg, 1)
    if f > 0.15 or len(sys.argv) > 1:
        m = np.median(np.array(joy), 0) if joy else 0
        print(f"{nom:26} orqasi ko'ringan nur {f:5.2f}%   {joy[:5]}")
print("tekshirildi:", len(nomlar))
