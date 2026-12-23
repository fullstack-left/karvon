"""Qahramon yig'uvchi: qismlar -> bitta atlas -> yaqin va uzoq GLB, rang, normal (va HD da ORM) rasmlari.

SIFAT = "tel": 1024 rang + 512 normal. SIFAT = "hd": 2048 rang + 2048 normal + 1024 ORM, fayl nomi <nom>_hd."""
import io
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), "/tmp/odam_py"]
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image
from scipy import ndimage as nd

import asos
import bosh as bs
import skelet as sk
import tor
import yuz as yz
from boyoq import soyala
from glb import Glb
from raster import normal, raster, toldir, uchburchak
from tor import aks, tangens4, teginma

ATLAS = 1024
SIFAT = "tel"
SINOV = None  # (papka, kliplar): harakatli sinov nusxalari
SFERA = np.random.default_rng(4).normal(size=(40, 3))
SFERA /= np.linalg.norm(SFERA, axis=1, keepdims=True)
# mato: (g'adir-budurlik, metallik, to'qima balandligi metr, to'qima turi)
MATO = {"paxta": (0.92, 0, 0.00022, "toqima"), "ipak": (0.55, 0, 0.00007, "toqima"), "jun": (0.97, 0, 0.0005, "momiq"), "charm": (0.55, 0, 0.00025, "momiq"),
        "temir": (0.40, 0.75, 0.00006, "momiq"), "bronza": (0.42, 0.75, 0.00006, "momiq"), "yogoch": (0.75, 0, 0.0002, "tola"), "soch": (0.62, 0, 0.0003, "tola"), "moyna": (0.95, 0, 0.0010, "tola")}
TAXMIN = {"etik": "charm", "tig": "temir", "nayza_uchi": "temir", "qalqoncha": "bronza", "dubulga": "temir", "zirh_parda": "temir", "zirh": "temir", "yelkalik": "temir",
          "soqol": "soch", "orim": "soch", "tayoq": "yogoch", "nayza": "yogoch", "popuk": "moyna", "qin": "charm", "dasta": "charm", "pichoq": "charm"}


def hd():
    return SIFAT == "hd"


def sifat(q):
    """Sifatni almashtiradi: 'tel' yoki 'hd'."""
    global SIFAT, ATLAS
    SIFAT, ATLAS, tor.ZICH = q, (2048 if q == "hd" else 1024), (2 if q == "hd" else 1)


def joyla(olcham, en, pad=3):
    """To'rtburchaklarni atlasga joylash (past-chap usuli)."""
    osmon = np.zeros(en, int)
    joy = {}
    for k in sorted(olcham, key=lambda k: (-olcham[k][1], -olcham[k][0])):
        w, h = olcham[k][0] + 2 * pad, olcham[k][1] + 2 * pad
        b = min(((osmon[x:x + w].max(), x) for x in range(0, en - w + 1, 2)))
        joy[k] = (b[1] + pad, b[0] + pad, w - 2 * pad, h - 2 * pad)
        osmon[b[1]:b[1] + w] = b[0] + h
    return joy, osmon.max()


def olcha(im, w, h):
    """Suzuvchi rasmni (H,W,k) w x h ga o'zgartiradi."""
    return np.stack([np.asarray(Image.fromarray(im[..., k].astype("f4"), "F").resize((w, h), Image.LANCZOS)) for k in range(im.shape[2])], 2)


def mikro(T, tur):
    """Mato to'qimasi balandligi."""
    r, m, b, x = MATO[tur]
    if x == "toqima":
        y_, x_ = np.mgrid[0:T.H, 0:T.W]
        n = tor.shovqin(T.H, T.W, 0.6, 3.0, 5, T.davriy) + tor.shovqin(T.H, T.W, 3.0, 0.6, 6, T.davriy) + 0.5 * ((y_ + x_) % 2 * 2 - 1)
    elif x == "tola":
        n = tor.shovqin(T.H, T.W, 7.0, 0.7, 7, T.davriy) * 1.4
    else:
        n = tor.shovqin(T.H, T.W, 1.0, 1.0, 8, T.davriy) + tor.shovqin(T.H, T.W, 3.0, 3.0, 9, T.davriy)
    return n * b


class Odam:
    def __init__(self, nom, cfg, bosh_k=1.0, soqol=0.0, soqol_past=0.0, soqol_tur=None):
        self.nom, self.cfg = nom, cfg
        self.soqol_tur = soqol_tur or {}
        self.B = bs.bosh_baland(cfg, soqol, soqol_past, bosh_k, self.soqol_tur)
        self.bosh_k = bosh_k
        self.qism = []
        self.yuz_c = {}
        self.kesim = None

    def qosh(self, T, joy, rang, uzoq=None, soya=1.0, qurol=False, ao=1.0, mato=None):
        """joy: atlasdagi o'lcham (telefon); rang: (H,W,3); uzoq: (qator, ustun) soni."""
        k = 2 if hd() else 1
        self.qism.append(dict(T=T, joy=(joy[0] * k, joy[1] * k), rang=rang, uzoq=uzoq, soya=soya, qurol=qurol, ao=ao, mato=mato or TAXMIN.get(T.nom, "paxta"), k="q%02d_%s" % (len(self.qism), T.nom)))
        return T

    # --- yordamchi
    def _torlar(self, uzoq):
        """Bo'laklar: kalit, P, N, uv (0..1), F, W, T, toifa."""
        for q in self.qism:
            T = q["T"]
            if uzoq:
                if q["uzoq"] is None:
                    continue
                a, b, z = T.qator, T.ustun, tor.ZICH
                T.qator = np.unique(np.round(np.interp(np.linspace(0, len(a) - 1, q["uzoq"][0]), range(len(a)), a)).astype(int))
                T.ustun = np.unique(np.round(np.interp(np.linspace(0, len(b) - 1, q["uzoq"][1]), range(len(b)), b)).astype(int))
                P, N, uv, F, tn = T.past(True)
                T.qator, T.ustun = a, b
            else:
                P, N, uv, F, tn = T.past(True)
            W = T.vazn(P, uv)
            toifa = "qurol" if q["qurol"] else "bosh" if T.nom == "soqol" else "tana"
            yield dict(k=q["k"], P=P, N=N, uv=uv, F=F, W=W, T=tn, toifa=toifa)
            if T.juft:
                P2, N2, F2, W2, T2 = aks(P, N, F, W, tn)
                yield dict(k=q["k"], P=P2, N=N2, uv=uv, F=F2, W=W2, T=T2, toifa=toifa)

    def _koz(self):
        v = self.B["v"]
        out = []
        n, hs = (16, (18, 32, 46, 60, 74)) if hd() else (10, (24, 46, 68))
        for a, b in ((14598, 14669), (14670, 14741)):
            e = v[a:b + 1]
            c, rr = (e.min(0) + e.max(0)) / 2, (e.max(0) - e.min(0)).mean() / 2
            c = self.B["fazo"](c)
            rr *= bs.BOSH_M * self.bosh_k
            P, uv, F = [c + (0, 0, rr)], [(0.5, 0.5)], []
            for th in hs:
                for k in range(n):
                    t, f = np.radians(th), 2 * np.pi * k / n
                    d = np.array([np.sin(t) * np.cos(f), np.sin(t) * np.sin(f), np.cos(t)])
                    P.append(c + d * rr)
                    uv.append((0.5 + 0.5 * d[0] / 0.97, 0.5 - 0.5 * d[1] / 0.97))
            for k in range(n):
                F.append((0, 1 + k, 1 + (k + 1) % n))
                for j in range(len(hs) - 1):
                    a0, b0 = 1 + j * n + k, 1 + j * n + (k + 1) % n
                    F += [(a0, a0 + n, b0 + n), (a0, b0 + n, b0)]
            P, uv = np.array(P), np.array(uv)
            N = (P - c) / rr
            W = np.zeros((len(P), sk.N))
            W[:, sk.IDX["Head"]] = 1
            out.append(dict(k="koz", P=P, N=N, uv=uv, F=np.array(F), W=W, T=tangens4(N, np.tile([1.0, 0, 0], (len(P), 1)), np.tile([0, 1.0, 0], (len(P), 1))), toifa="bosh", markaz=c, r=rr))
        return out

    def _ogiz(self):
        """Og'iz ichi: lab ortidagi qorong'i cho'ntak, yuqorida tishlar."""
        a, b = (9, 6) if hd() else (6, 4)
        x, y = np.linspace(-1, 1, a), np.linspace(0, 1, b)
        q = self.B["ogiz"]  # labning o'rta va burchak nuqtalari (skelet fazosi)
        X, Y = np.meshgrid(x, y)
        m, u = q["orta"], q["burchak"]
        P = np.stack([X * u[0] * 0.96, m[1] + 0.0085 - 0.025 * Y, (m[2] - 0.0115) + (u[2] - m[2] + 0.001) * X ** 2 - 0.020 * Y ** 1.3], 2).reshape(-1, 3)
        N = np.tile([0.0, 0, 1], (len(P), 1))
        i = np.arange(a * b).reshape(b, a)
        F = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:]], 2).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, 1:], i[:-1, 1:]], 2).reshape(-1, 3)])
        W = np.zeros((len(P), sk.N))
        W[:, sk.IDX["Head"]] = 1
        uv = np.stack([(X + 1) / 2, Y], 2).reshape(-1, 2)
        return dict(k="ogiz", P=P, N=N, uv=uv, F=F, W=W, T=tangens4(N, np.tile([1.0, 0, 0], (len(P), 1)), np.tile([0, 1.0, 0], (len(P), 1))), toifa="bosh")

    def yig(self, bosh_n=1500, qol_n=330, uzoq_bosh=120, uzoq_qol=26, bosh_joy=(520, 340), boyin_joy=(150, 50), qol_joy=(150, 146), koz_joy=(64, 64), ogiz_joy=(64, 40), png_uzoq=256):
        B = self.B
        kk = 2 if hd() else 1
        olch = {q["k"]: q["joy"] for q in self.qism}
        olch.update({n: (j[0] * kk, j[1] * kk) for n, j in dict(bosh=bosh_joy, boyin=boyin_joy, qol=qol_joy, koz=koz_joy, ogiz=ogiz_joy).items()})
        joy, baland = joyla(olch, ATLAS)
        assert baland <= ATLAS, f"{self.nom}: atlasga sig'madi: {baland}"
        self.joy = joy
        if hd():
            bosh_n, qol_n = int(bosh_n * 2.7), int(qol_n * 2.4)
        Q = self.Q = bs.qol(self.cfg, qol_n)

        def yig1(uzoq):
            t = list(self._torlar(uzoq))
            for q in t:
                q["px"] = self._uv(q["uv"], joy[q["k"]])
            P, N, uv, F = bs.bosh_past(B, uzoq_bosh if uzoq else bosh_n, self.kesim)
            m = uv[:, 0] > 0.63
            px = np.where(m[:, None], yz.bosh_uv(uv, joy["bosh"]), yz.quti_uv(uv, yz.BQUTI, joy["boyin"]))
            t.append(dict(k="bosh", P=P, N=N, px=px, F=F, W=bs.bosh_vazn(P), T=uchtangens(P, N, px, F), toifa="bosh"))
            q = Q["past"] if not uzoq else bs.qol(self.cfg, uzoq_qol)["past"]
            px = yz.quti_uv(q[2], self.qq, joy["qol"])
            T = uchtangens(q[0], q[1], px, q[3])
            t.append(dict(k="qol", P=q[0], N=q[1], px=px, F=q[3], W=q[4], T=T, toifa="tana"))
            P2, N2, F2, W2, T2 = aks(q[0], q[1], q[3], q[4], T)
            t.append(dict(k="qol", P=P2, N=N2, px=px, F=F2, W=W2, T=T2, toifa="tana"))
            if not uzoq:
                for q in self._koz() + [self._ogiz()]:
                    q["px"] = self._uv(q["uv"], joy[q["k"]])
                    t.append(q)
                self._shakllar(t)
            return t

        u = np.vstack([Q["VT"][Q["FT"][i]] for i in Q["yuz"]])
        self.qq = (u[:, 0].min(), u[:, 0].max(), u[:, 1].min(), u[:, 1].max())
        yaqin = yig1(False)
        self._ao(yaqin)
        rang, nrm, orm = self._boya(yaqin)
        papka = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        nom = self.nom + ("_hd" if hd() else "")
        rang.save(f"{papka}/tekstura/{nom}.png")
        if hd():
            nrm.save(f"{papka}/tekstura/{nom}_n.png")
            orm.save(f"{papka}/tekstura/{nom}_orm.png")
        else:
            nrm.resize((512, 512), Image.BOX).save(f"{papka}/tekstura/{nom}_n.png")
        n1 = self._yoz(yaqin, rang.resize((1024, 1024), Image.LANCZOS) if hd() else rang, f"{papka}/glb/{nom}.glb", nom)
        n2 = "-"
        if not hd():
            uz = yig1(True)
            n2 = self._yoz(uz, rang.resize((png_uzoq, png_uzoq), Image.LANCZOS), f"{papka}/glb/{nom}_uzoq.glb", nom + "_uzoq")
        print(f"{nom}: yaqin {n1} = {sum(n1.values())}, uzoq {n2}, atlas {baland}/{ATLAS}", flush=True)
        if SINOV:  # harakatli to'liq nusxa (rasmga olish va tekshirish uchun)
            self.harakatlar = SINOV[1]
            self._yoz(yaqin, rang, f"{SINOV[0]}/{nom}.glb", nom)
            if nom == "karvonboshi":  # umumiy harakatlar fayli: uzoq nusxa + hamma klip
                self._yoz(uz, rang.resize((png_uzoq, png_uzoq), Image.LANCZOS), f"{papka}/glb/harakatlar.glb", "namuna")
            self.harakatlar = None
        return n1, n2

    @staticmethod
    def _uv(uv, j):
        return np.stack([j[0] + 0.5 + uv[:, 0] * (j[2] - 1), j[1] + 0.5 + uv[:, 1] * (j[3] - 1)], 1)

    def _shakllar(self, t):
        """Yuz shakllari: zich boshdagi siljish kam uchburchakli bosh va soqolga ko'chiriladi."""
        S = bs.shakllar(self.B)
        kz = [q for q in t if q["k"] == "koz"]
        for q in t:
            if q["toifa"] != "bosh":
                continue
            q["shakl"] = {}
            for nom, f in S.items():
                if q["k"] in ("koz", "ogiz"):
                    dP, dN = np.zeros_like(q["P"]), np.zeros_like(q["P"])
                    if q["k"] == "ogiz" and nom == "ogiz":
                        dP[:, 1] = -0.007 * np.clip((q["uv"][:, 1] - 0.45) / 0.55, 0, 1)
                else:
                    dP, dN = f(q["P"], q["N"], soqol=q["k"] != "bosh")
                    if nom == "kiprik" and q["k"] == "bosh":  # yopilgan qovoq ko'z olmasidan tashqarida qolsin
                        for e in kz:
                            y = q["P"] + dP - e["markaz"]
                            l = np.linalg.norm(y, axis=1)
                            m = (np.linalg.norm(dP, axis=1) > 0.0012) & (l < e["r"] * 1.07) & (y[:, 2] > 0)
                            dP[m] += (y[m] / l[m, None]) * (e["r"] * 1.07 - l[m])[:, None]
                q["shakl"][nom] = (dP, dN)

    def _ao(self, t):
        """Yumshoq soya: har qism nuqtalaridan nur otib, atrofi qanchalik to'silganini o'lchaydi."""
        V, F, o = [], [], 0
        tz = uchburchak([self.B["F"][i] for i in self.B["bosh"]])
        for q in t:
            if q["toifa"] == "qurol" or q["k"] in ("bosh", "ogiz"):
                continue
            V.append(q["P"]); F.append(q["F"] + o); o += len(q["P"])
        V.append(self.B["P"]); F.append(tz + o)
        V = np.vstack(V)
        tr = BVHTree.FromPolygons([Vector(p) for p in V], np.vstack(F).tolist())

        def olch(P, N, uz):
            r = np.zeros(len(P))
            for i, (p, n) in enumerate(zip(P, N)):
                d = SFERA + n * 1.02
                d /= np.linalg.norm(d, axis=1, keepdims=True)
                q = Vector(p + n * 0.007)
                s = 0.0
                for x in d:
                    h = tr.ray_cast(q, Vector(x), uz)
                    s += 1.0 if h[0] is None else (h[3] / uz) ** 0.8 * 0.6
                r[i] = s / len(d)
            return r

        for q in self.qism:
            T = q["T"]
            a, b = max(6, min(26, T.H // 9)), max(8, min(30, T.W // 10))
            i, j = np.linspace(0, T.H - 1, a).round().astype(int), np.linspace(0, T.W - 1, b).round().astype(int)
            P, N = T.P[np.ix_(i, j)].reshape(-1, 3), T.N0[np.ix_(i, j)].reshape(-1, 3)
            g = np.maximum(olch(P, N, 0.30).reshape(a, b), 0.42)
            if "yeng" in T.nom and len(g) > 8:
                g[:7] = np.maximum(g[:7], g[7:8].mean() * 0.95)
            q["aox"] = np.clip(nd.zoom(nd.gaussian_filter(g, 0.6), (T.H / a, T.W / b), order=1, mode="nearest", grid_mode=True), 0, 1)
        hy = np.concatenate([self.B["bosh"], self.B["boyin"]])
        ids = np.unique(np.concatenate([self.B["F"][i] for i in hy]))
        n = normal(self.B["P"], uchburchak([self.B["F"][i] for i in hy]))
        g = np.ones(len(self.B["P"]))
        g[ids] = olch(self.B["P"][ids], n[ids], 0.16)
        self.bosh_ao, self.bosh_n = g, n
        ids = np.unique(np.concatenate([self.Q["F"][i] for i in self.Q["yuz"]]))
        g = np.ones(len(self.Q["P"]))
        g[ids] = olch(self.Q["P"][ids], self.Q["Pn"][ids], 0.10)
        self.qol_ao = g

    def _boya(self, t):
        A = np.ones((ATLAS, ATLAS, 3)) * 0.5
        Nm = np.zeros((ATLAS, ATLAS, 3)) + (0, 0, 1.0)
        O = np.zeros((ATLAS, ATLAS, 3)) + (1.0, 0.9, 0.0)
        band = np.zeros((ATLAS, ATLAS), bool)

        def qoy(im, j, n=None, o=None):
            x, y, w, h = j
            A[y:y + h, x:x + w] = np.clip(olcha(np.clip(im, 0, 1), w, h), 0, 1)
            if n is not None:
                Nm[y:y + h, x:x + w] = olcha(n, w, h)
            if o is not None:
                O[y:y + h, x:x + w] = np.clip(olcha(o, w, h), 0, 1)
            band[y:y + h, x:x + w] = True

        ks, ka = (0.55, 0.42) if hd() else (0.90, 0.72)  # HD da soyani normal va ORM beradi
        for q in self.qism:
            T = q["T"]
            a0 = np.clip(q["aox"] * 1.12, 0, 1)
            s = T.soya(q["soya"] * ks) * (1 - q["ao"] * ka * (1 - a0))
            g, m, _, _ = MATO[q["mato"]]
            o = np.stack([1 - q["ao"] * (1 - a0) * 0.9, np.clip(g + (q["rang"].mean(2) - 0.4) * -0.10, 0.05, 1), np.full(a0.shape, float(m))], 2)
            qoy(soyala(q["rang"], s), self.joy[q["k"]], T.normal_rasm(mikro(T, q["mato"]) if hd() else None), o)
        B = self.B
        past = [q for q in t if q["k"] == "bosh"][0]
        ss = 1 if hd() else 2
        for nom, yuzlar in (("bosh", B["bosh"]), ("boyin", B["boyin"])):
            x, y, w, h = self.joy[nom]
            T, Tu = uchburchak([B["F"][i] for i in yuzlar]), uchburchak([B["FT"][i] for i in yuzlar])
            uv = B["VT"][Tu.reshape(-1)]
            j0 = (0, 0, w * ss, h * ss)
            px = yz.bosh_uv(uv, j0) if nom == "bosh" else yz.quti_uv(uv, yz.BQUTI, j0)
            v = T.reshape(-1)
            At = np.c_[B["Q"][v], self.bosh_n[v], uv, self.bosh_ao[v], B["P"][v]]
            im, m = raster(px, np.arange(len(px)).reshape(-1, 3), At, w * ss, h * ss)
            c, hb, gr = yz.yuz_rang(im[..., :3], im[..., 3:6], im[..., 6:8], self.yuz_c, 3, self.soqol_tur)
            ao = np.clip(im[..., 8] * 1.12, 0, 1)
            c = soyala(c, 1 - (0.40 if hd() else 0.62) * (1 - ao))
            n = yuza_normal(toldir(im[..., 9:12], m), toldir(im[..., 3:6], m), toldir(hb[..., None], m)[..., 0])
            # kam uchburchakli boshning o'z asosi
            pp = (past["px"] - (x, y)) * ss
            lo, lm = raster(pp, past["F"], np.c_[past["N"], past["T"]], w * ss, h * ss)
            lo = toldir(lo, lm)
            nt = teginma(n, lo[..., :3], lo[..., 3:6], np.where(lo[..., 6] < 0, -1.0, 1.0))
            qoy(toldir(c, m), self.joy[nom], toldir(nt, m), toldir(np.stack([1 - 0.8 * (1 - ao), gr, 0 * gr], 2), m))
        x, y, w, h = self.joy["qol"]
        Q = self.Q
        T, Tu = uchburchak([Q["F"][i] for i in Q["yuz"]]), uchburchak([Q["FT"][i] for i in Q["yuz"]])
        uv, v = Q["VT"][Tu.reshape(-1)], T.reshape(-1)
        im, m = raster(yz.quti_uv(uv, self.qq, (0, 0, w * ss, h * ss)), np.arange(len(v)).reshape(-1, 3), np.c_[Q["Pn"][v], uv, self.qol_ao[v], Q["P"][v]], w * ss, h * ss)
        c, hb = yz.qol_rang(im[..., :3], im[..., 3:5], self.yuz_c["teri"], self.yuz_c.get("qari", 0))
        ao = np.clip(im[..., 5] * 1.15, 0, 1)
        c = soyala(c, 1 - (0.45 if hd() else 0.75) * (1 - ao))
        n = yuza_normal(toldir(im[..., 6:9], m), toldir(im[..., :3], m), hb)
        pq = [q for q in t if q["k"] == "qol"][0]
        lo, lm = raster((pq["px"] - (x, y)) * ss, pq["F"], np.c_[pq["N"], pq["T"]], w * ss, h * ss)
        lo = toldir(lo, lm)
        nt = teginma(n, lo[..., :3], lo[..., 3:6], np.where(lo[..., 6] < 0, -1.0, 1.0))
        qoy(toldir(c, m), self.joy["qol"], toldir(nt, m), toldir(np.stack([1 - 0.8 * (1 - ao), np.full(ao.shape, 0.62), 0 * ao], 2), m))
        e = yz.kozlar(256, self.yuz_c.get("koz", "#4a2c17"))
        qoy(e, self.joy["koz"], np.zeros((8, 8, 3)) + (0, 0, 1.0), np.zeros((8, 8, 3)) + (1, 0.12, 0))
        qoy(yz.ogiz_rang(128, 80, self.yuz_c.get("qari", 0)), self.joy["ogiz"], np.zeros((8, 8, 3)) + (0, 0, 1.0), np.zeros((8, 8, 3)) + (0.7, 0.45, 0))
        rasm = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype("u1"))
        Nm = Nm / np.maximum(np.linalg.norm(Nm, axis=2, keepdims=True), 1e-6)
        return rasm(toldir(A, band)), rasm(toldir(Nm, band) * 0.5 + 0.5), rasm(toldir(O, band)).resize((1024, 1024), Image.BOX)

    def _yoz(self, t, im, yol, nom):
        g = Glb()
        g.skelet(getattr(self, "masshtab", 1.0))
        b = io.BytesIO()
        im.convert("RGB").save(b, "PNG", optimize=True)
        m = g.material(self.nom, b.getvalue())
        soni = {}
        uzoq = nom.endswith("_uzoq") or nom == "namuna"
        for toifa in ("tana", "bosh", "qurol"):
            q = [x for x in t if (x["toifa"] if not (uzoq and x["toifa"] == "bosh") else "tana") == toifa]
            if not q:
                continue
            o, F = 0, []
            for x in q:
                F.append(x["F"] + o)
                o += len(x["P"])
            P, N, px, W, T = (np.vstack([x[i] for x in q]) for i in ("P", "N", "px", "W", "T"))
            F = np.vstack(F)
            shakl = None
            if toifa == "bosh" and "shakl" in q[0]:
                shakl = {n: tuple(np.vstack([x["shakl"][n][i] for x in q]) for i in (0, 1)) for n in q[0]["shakl"]}
            g.tor(nom + {"tana": "", "bosh": "_bosh", "qurol": "_qurol"}[toifa], P, N, px / ATLAS, F, W, m, None if uzoq else T, shakl)
            soni[toifa] = len(F)
        for h in getattr(self, "harakatlar", None) or []:
            g.harakat(*h)
        g.saqla(yol)
        return soni


def uchtangens(P, N, px, F):
    """Uchburchakli to'r uchun tangent (n,4)."""
    e1, e2 = P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]
    a, b = px[F[:, 1]] - px[F[:, 0]], px[F[:, 2]] - px[F[:, 0]]
    d = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    d = np.where(np.abs(d) < 1e-9, 1e-9, d)[:, None]
    U, V = (e1 * b[:, 1:2] - e2 * a[:, 1:2]) / d, (e2 * a[:, 0:1] - e1 * b[:, 0:1]) / d
    y = np.abs(d)  # katta uchburchak kuchliroq
    u, v = np.zeros_like(P), np.zeros_like(P)
    for k in range(3):
        np.add.at(u, F[:, k], U * y)
        np.add.at(v, F[:, k], V * y)
    return tangens4(N, u, -v)


def yuza_normal(P, N, h):
    """Balandlik h (metr) qo'shilgan yuzaning normali: silliq N ustiga mayda relyef."""
    du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0)
    lu, lv = (np.maximum(np.linalg.norm(a, axis=2, keepdims=True), 5e-5) for a in (du, dv))
    hu, hv = np.gradient(h, axis=1)[..., None], np.gradient(h, axis=0)[..., None]
    n = N - np.clip(hu / lu, -1.2, 1.2) * du / lu - np.clip(hv / lv, -1.2, 1.2) * dv / lv
    return n / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
