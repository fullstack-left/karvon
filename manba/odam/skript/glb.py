"""GLB yozuvchi: skelet, terili to'rlar, bitta tekstura, harakatlar. Blendersiz, nomlar aniq saqlanadi."""
import json
import struct

import numpy as np

import skelet as sk


class Glb:
    def __init__(self):
        self.b = bytearray()
        self.j = dict(asset={"version": "2.0", "generator": "Karvon odam skripti"}, scene=0, scenes=[{"nodes": [0]}], nodes=[], meshes=[],
                      skins=[], accessors=[], bufferViews=[], buffers=[], materials=[], textures=[], images=[], samplers=[{"magFilter": 9729, "minFilter": 9987, "wrapS": 33071, "wrapT": 33071}],
                      animations=[])

    def kor(self, a, nishon=None):
        while len(self.b) % 4:
            self.b.append(0)
        o = len(self.b)
        d = a if isinstance(a, (bytes, bytearray)) else a.tobytes()
        self.b += d
        v = {"buffer": 0, "byteOffset": o, "byteLength": len(d)}
        if nishon:
            v["target"] = nishon
        self.j["bufferViews"].append(v)
        return len(self.j["bufferViews"]) - 1

    def acc(self, a, tur, nishon=None, chegara=False, norm=False):
        ct = {"float32": 5126, "uint16": 5123, "uint32": 5125, "uint8": 5121, "int16": 5122}[a.dtype.name]
        q = {"bufferView": self.kor(a, nishon), "componentType": ct, "count": len(a), "type": tur}
        if norm:
            q["normalized"] = True
        if chegara:
            q["min"], q["max"] = (np.atleast_1d(f(0)).tolist() for f in (a.min, a.max))
        self.j["accessors"].append(q)
        return len(self.j["accessors"]) - 1

    def material(self, nom, png, ikki=True):
        im = self.kor(png)
        self.j["images"].append({"bufferView": im, "mimeType": "image/png", "name": nom})
        self.j["textures"].append({"source": len(self.j["images"]) - 1, "sampler": 0})
        self.j["materials"].append({"name": nom, "doubleSided": ikki, "pbrMetallicRoughness": {
            "baseColorTexture": {"index": len(self.j["textures"]) - 1}, "metallicFactor": 0.0, "roughnessFactor": 0.9}})
        return len(self.j["materials"]) - 1

    def skelet(self, masshtab=1.0):
        q = sk.kvat(sk.RL0)
        self.j["nodes"].append({"name": "Odam", "children": [1]})
        self.j["nodes"].append({"name": "Skelet", "children": [2]})
        if masshtab != 1:
            self.j["nodes"][1]["scale"] = [masshtab] * 3
        for i, n in enumerate(sk.NOM):
            d = {"name": n, "rotation": q[i].tolist(), "translation": sk.TL0[i].tolist()}
            c = [k + 2 for k in range(sk.N) if sk.OTA[k] == i]
            if c:
                d["children"] = c
            self.j["nodes"].append(d)
        m = np.zeros((sk.N, 4, 4), "f4")
        for i in range(sk.N):
            R = sk.R0[i].T
            m[i, :3, :3], m[i, :3, 3], m[i, 3, 3] = R, -R @ sk.BOSH[i], 1
        ib = self.acc(m.transpose(0, 2, 1).reshape(-1, 16).astype("f4"), "MAT4")
        self.j["skins"].append({"name": "Skelet", "joints": list(range(2, 2 + sk.N)), "skeleton": 2, "inverseBindMatrices": ib})

    def tor(self, nom, P, Nr, UV, F, W, mat, T=None, shakl=None):
        """W: (n, suyak) zich jadval. Eng katta 4 tasi olinadi. T: tangent (n,4). shakl: {nom: (dP, dN)} yuz harakati."""
        k = np.argsort(-W, 1)[:, :4]
        w = np.take_along_axis(W, k, 1)
        w[w < 0.01] = 0
        w = w / w.sum(1, keepdims=True)
        k = np.where(w > 0, k, 0)
        a = {"POSITION": self.acc(P.astype("f4"), "VEC3", 34962, True), "NORMAL": self.acc(Nr.astype("f4"), "VEC3", 34962),
             "TEXCOORD_0": self.acc(UV.astype("f4"), "VEC2", 34962), "JOINTS_0": self.acc(k.astype("u1"), "VEC4", 34962),
             "WEIGHTS_0": self.acc(w.astype("f4"), "VEC4", 34962)}
        if T is not None:
            a["TANGENT"] = self.acc(T.astype("f4"), "VEC4", 34962)
        ix = self.acc(F.astype("u2").reshape(-1), "SCALAR", 34963)
        p = {"attributes": a, "indices": ix, "material": mat}
        m = {"name": nom, "primitives": [p]}
        if shakl:
            p["targets"] = [{"POSITION": self.acc(d.astype("f4"), "VEC3", 34962, True), "NORMAL": self.acc(n.astype("f4"), "VEC3", 34962)} for d, n in shakl.values()]
            m["weights"], m["extras"] = [0.0] * len(shakl), {"targetNames": list(shakl)}
        self.j["meshes"].append(m)
        self.j["nodes"].append({"name": nom, "mesh": len(self.j["meshes"]) - 1, "skin": 0})
        self.j["nodes"][1]["children"].append(len(self.j["nodes"]) - 1)

    def harakat(self, nom, Q, H, joy=None, fps=30):
        """Q: (kadr, suyak, 4) mahalliy kvaternion; H: (kadr, 3) Hips mahalliy joyi."""
        t = self.acc((np.arange(len(Q)) / fps).astype("f4"), "SCALAR", None, True)
        an = {"name": nom, "channels": [], "samplers": []}

        def yoz(i, yol, a, tur):
            an["samplers"].append({"input": t, "output": self.acc(a.astype("f4"), tur), "interpolation": "LINEAR"})
            an["channels"].append({"sampler": len(an["samplers"]) - 1, "target": {"node": i + 2, "path": yol}})

        Q = Q.copy()
        for f in range(1, len(Q)):  # qisqa yo'l
            Q[f][(Q[f] * Q[f - 1]).sum(-1) < 0] *= -1
        for i in range(sk.N):
            if sk.NOM[i] == "Root" or "HandItem" in sk.NOM[i]:
                continue
            yoz(i, "rotation", Q[:, i], "VEC4")
        yoz(sk.IDX["Hips"], "translation", H, "VEC3")
        t0 = self.acc(np.zeros(1, "f4"), "SCALAR", None, True)
        for i, x in (joy or {}).items():  # etak zanjirlarining boshi (o'tirganda son bilan ko'chadi)
            if np.ptp(x, axis=0).max() < 1e-5:
                an["samplers"].append({"input": t0, "output": self.acc(x[:1].astype("f4"), "VEC3"), "interpolation": "LINEAR"})
                an["channels"].append({"sampler": len(an["samplers"]) - 1, "target": {"node": i + 2, "path": "translation"}})
            else:
                yoz(i, "translation", x, "VEC3")
        self.j["animations"].append(an)

    def saqla(self, yol):
        self.j["buffers"] = [{"byteLength": len(self.b)}]
        j = {k: v for k, v in self.j.items() if v != []}
        js = json.dumps(j, separators=(",", ":")).encode()
        js += b" " * (-len(js) % 4)
        self.b += b"\0" * (-len(self.b) % 4)
        with open(yol, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(self.b)))
            f.write(struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(self.b), 0x004E4942) + self.b)
