"""Oddiy GLB yozuvchi: nomlangan to'rlar, har biri (nom, P, N, UV, rang, uchburchak). Materialni o'yin o'zi beradi."""
import json
import struct

import numpy as np


def yoz(fayl, torlar):
    buf, korinish, accessor, mesh, node = b"", [], [], [], []

    def qosh(a, komponent, tur, nishon, chek=False):
        nonlocal buf
        x = a.tobytes()
        korinish.append({"buffer": 0, "byteOffset": len(buf), "byteLength": len(x), "target": nishon})
        buf += x + b"\0" * (-len(x) % 4)
        q = {"bufferView": len(korinish) - 1, "componentType": komponent, "count": len(a), "type": tur}
        if chek:
            q |= {"min": a.min(0).tolist(), "max": a.max(0).tolist()}
        if komponent == 5121:
            q["normalized"] = True
        accessor.append(q)
        return len(accessor) - 1

    for nom, P, N, U, C, T in torlar:
        C = np.clip(np.c_[C, np.ones(len(C))] if C.shape[1] == 3 else C, 0, 1)
        belgi = {
            "POSITION": qosh(P.astype("<f4"), 5126, "VEC3", 34962, True),
            "NORMAL": qosh(N.astype("<f4"), 5126, "VEC3", 34962),
            "TEXCOORD_0": qosh(U.astype("<f4"), 5126, "VEC2", 34962),
            "COLOR_0": qosh((C * 255 + 0.5).astype("u1"), 5121, "VEC4", 34962),
        }
        tartib = qosh(T.astype("<u4" if len(P) > 65535 else "<u2").ravel(), 5125 if len(P) > 65535 else 5123, "SCALAR", 34963)
        mesh.append({"name": nom, "primitives": [{"attributes": belgi, "indices": tartib, "mode": 4}]})
        node.append({"name": nom, "mesh": len(mesh) - 1})
    j = {"asset": {"version": "2.0", "generator": "manba/tabiat/glb.py"}, "scene": 0, "scenes": [{"nodes": list(range(len(node)))}],
         "nodes": node, "meshes": mesh, "accessors": accessor, "bufferViews": korinish, "buffers": [{"byteLength": len(buf)}]}
    j = json.dumps(j, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    with open(fayl, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(buf)))
        f.write(struct.pack("<I4s", len(j), b"JSON") + j)
        f.write(struct.pack("<I4s", len(buf), b"BIN\0") + buf)
