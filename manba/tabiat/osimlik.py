"""O'simliklarning 3D shakli -> game/assets/tabiat/osimlik.glb (har tur: boy va yengil nusxa) va uzoqdan ko'rinadigan
rasmi -> karta.png (8 x 4 katak, 256 nuqtadan: har tur ikki tomondan).

  python3 manba/tabiat/osimlik.py      (barg.py dan keyin; numpy, numba, pillow)

Rasm shu 3D shaklning o'zidan olinadi, shuning uchun yaqindagi va uzoqdagi nusxa bir xil ko'rinadi.
Rang kanali: R soya (ich tomoni to'q), G shamolda tebranish, B tasodifiy tus.
"""
import json
import math
import os
import random

import numpy as np
from numba import njit
from PIL import Image

from glb import yoz

CHIQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "game", "assets", "tabiat")
USTUN, QATOR, CHET = 4, 5, 4 / 512  # barg.png kataklari
PO_SAKSOVUL, PO_TERAK = 16, 17
V = lambda *a: np.array(a, float)


def birlik(v):
    return v / max(np.linalg.norm(v), 1e-9)


class Osimlik:
    """Skelet: novdalar [(nuqtalar, radiuslar)] va barg kartalari. Undan boy va yengil to'r yasaladi."""

    def __init__(s, urug, po=PO_SAKSOVUL, tus=(1, 1, 1)):
        s.r = random.Random(urug)
        s.novda, s.karta, s.po, s.tus = [], [], po, tus

    def yur(s, p, d, uzun, r0, r1, n=5, burama=0.25, tik=0.0):
        """Burama novda: tik > 0 tepaga, < 0 pastga tortadi."""
        q, rad = [p.copy()], [r0]
        for i in range(n):
            d = birlik(d + V(s.r.gauss(0, burama), s.r.gauss(0, burama) + tik, s.r.gauss(0, burama)))
            p = p + d * uzun / n
            q.append(p.copy())
            rad.append(r0 + (r1 - r0) * (i + 1) / n)
        s.novda.append((q, rad))
        return q, d

    def bargla(s, p, d, eni, boyi, katak, egil=0.0):
        s.karta.append((p, birlik(d), eni, boyi, katak, egil, s.r.random()))

    def yon(s, d, burchak):
        """d dan `burchak` ga og'gan tasodifiy yo'nalish."""
        k = V(s.r.gauss(0, 1), s.r.gauss(0, 1), s.r.gauss(0, 1))
        k = birlik(k - d * (k @ d))
        return birlik(d * math.cos(burchak) + k * math.sin(burchak))

    def tor(s, boy):
        N, U, C, P, T = [], [], [], [], []
        kartalar = s.karta
        katta = 1.0
        if not boy and len(kartalar) > 9:
            nisbat = 0.50 if len(kartalar) > 24 else 0.65
            kartalar = s.r.sample(kartalar, max(int(len(kartalar) * nisbat), 7))
            katta = nisbat ** -0.30
        hamma = np.array([p + d * b * 0.5 for p, d, e, b, *_ in s.karta] or [V(0, 1, 0)])
        orta, yoy = hamma.mean(0), np.maximum(np.abs(hamma - hamma.mean(0)).max(0), 0.2) + 0.3
        tepa = max(hamma[:, 1].max(), 0.4)
        eng = max(max(r) for _, r in s.novda) if s.novda else 1
        for q, rad in s.novda:
            if not boy and max(rad) < eng * 0.28:
                continue
            tom = (7 if max(rad) > eng * 0.6 else 5 if max(rad) > eng * 0.3 else 3) if boy else (4 if max(rad) > eng * 0.6 else 3)
            if not boy and len(q) > 4:
                q, rad = q[::2] + ([q[-1]] if len(q) % 2 == 0 else []), rad[::2] + ([rad[-1]] if len(rad) % 2 == 0 else [])
            bosh, uz = len(P), 0.0
            yon = birlik(np.cross(q[1] - q[0], V(0.3, 0.1, 1)))
            for i, (p, r) in enumerate(zip(q, rad)):
                d = birlik(q[min(i + 1, len(q) - 1)] - q[max(i - 1, 0)])
                yon = birlik(yon - d * (yon @ d))
                bik = np.cross(d, yon)
                if i:
                    uz += np.linalg.norm(p - q[i - 1])
                v = abs((uz / 1.6 + 1) % 2 - 1)
                for k in range(tom + 1):
                    a = 2 * math.pi * k / tom
                    n = yon * math.cos(a) + bik * math.sin(a)
                    P.append(p + n * r)
                    N.append(n)
                    U.append(s.uv(s.po, min(k / tom, 1), 0.05 + 0.9 * v))
                    ich = np.clip(np.linalg.norm((p - orta) / yoy), 0.35, 1) if s.karta else 1.0
                    C.append((0.55 + 0.45 * ich, min((p[1] / tepa) ** 2 * 0.5, 1), 0.5))
            for i in range(len(q) - 1):
                for k in range(tom):
                    a = bosh + i * (tom + 1) + k
                    T += [(a, a + tom + 1, a + 1), (a + 1, a + tom + 1, a + tom + 2)]
        for p, d, eni, boyi, katak, egil, tus in kartalar:
            eni, boyi = eni * katta, boyi * katta
            tashqi = birlik((p + d * boyi * 0.5 - orta) / yoy + V(0, 0.25, 0))
            w = np.cross(d, tashqi + V(s.r.gauss(0, 0.5), s.r.gauss(0, 0.5), s.r.gauss(0, 0.5)))
            w = birlik(w) if np.linalg.norm(w) > 1e-3 else V(1, 0, 0)
            qator = 2 if egil else 1
            bosh = len(P)
            yuz = np.cross(w, d)
            for j in range(qator + 1):
                t = j / qator
                o = p + d * boyi * t - yuz * egil * boyi * t * t - V(0, 1, 0) * abs(egil) * 0.4 * boyi * t * t
                for u in (0, 1):
                    x = o + w * eni * (u - 0.5)
                    P.append(x)
                    m = (x - orta) / yoy
                    N.append(birlik(birlik(m) * 0.8 + V(0, 0.45, 0) + tashqi * 0.4))
                    U.append(s.uv(katak, u, 1 - t))
                    ich = np.clip(np.linalg.norm(m) * 0.75 + 0.30 * x[1] / tepa, 0, 1)
                    C.append((0.42 + 0.58 * ich, min((x[1] / tepa) * 0.45 + t * 0.55, 1), tus))
            for j in range(qator):
                a = bosh + j * 2
                T += [(a, a + 2, a + 1), (a + 1, a + 2, a + 3)]
        return tuple(np.array(k, float) for k in (P, N, U, C)) + (np.array(T, int),)

    @staticmethod
    def uv(katak, u, v):
        return ((katak % USTUN + CHET + u * (1 - 2 * CHET)) / USTUN, (katak // USTUN + CHET + v * (1 - 2 * CHET)) / QATOR)


def saksovul(urug, boy, qalin, katak, soni, karta, osil, novda=(3, 4)):
    o = Osimlik(urug)
    n = o.r.randint(*novda)
    for i in range(n):
        a = i / n * 6.283 + o.r.uniform(-0.4, 0.4)
        d = V(math.cos(a) * 0.55, 1, math.sin(a) * 0.55)
        q, d = o.yur(V(math.cos(a), 0, math.sin(a)) * qalin * 0.8 - V(0, 0.15, 0), d, boy * 0.55, qalin, qalin * 0.55, 7, 0.26, 0.20)
        for _ in range(3):
            z, e = o.yur(q[o.r.randint(3, 7)], o.yon(d, o.r.uniform(0.4, 1.0)), boy * 0.38, qalin * 0.42, qalin * 0.16, 5, 0.32, 0.12)
            for k in range(soni):
                i2 = o.r.randint(1, 5)
                b = karta * o.r.uniform(0.8, 1.15)
                o.bargla(z[i2], o.yon(birlik(e + V(0, 0.25, 0)), o.r.uniform(0.2, 1.1)), b, b, katak, osil)
    return o


def quruq(urug):
    """Qurib qolgan saksovul: oqargan, burama tana."""
    o = Osimlik(urug)
    for i in range(3):
        a = i * 2.1 + o.r.uniform(-0.3, 0.3)
        q, d = o.yur(V(0, -0.12, 0), V(math.cos(a), 0.55, math.sin(a)), 1.9, 0.12, 0.05, 8, 0.30, -0.02)
        for _ in range(3):
            z, e = o.yur(q[o.r.randint(3, 8)], o.yon(d, 0.9), 0.9, 0.045, 0.012, 5, 0.32, 0.08)
            o.yur(z[3], o.yon(e, 0.9), 0.45, 0.018, 0.006, 3, 0.3, 0.05)
    return o


def tup(urug, katak, soni, eni, boyi, ogish, yoy=0.10, egil=0.12, novda=0, qalin=0.02, markaz=1):
    """Poyasiz buta: kartalar bir tupdan tashqariga ochiladi."""
    o = Osimlik(urug)
    for i in range(soni):
        a = i / soni * 6.283 + o.r.uniform(-0.25, 0.25)
        k = V(math.cos(a), 0, math.sin(a))
        g = ogish * o.r.uniform(0.55, 1.15)
        o.bargla(k * yoy * o.r.uniform(0.4, 1.0) - V(0, 0.04, 0), birlik(V(0, math.cos(g), 0) + k * math.sin(g)),
                 eni * o.r.uniform(0.85, 1.1), boyi * o.r.uniform(0.8, 1.08), katak, egil)
    for i in range(markaz):
        o.bargla(V(0, -0.03, 0), o.yon(V(0, 1, 0), 0.12), eni, boyi, katak, 0.0)
    for i in range(novda):
        a = i / novda * 6.283 + 0.4
        o.yur(V(0, -0.08, 0), V(math.cos(a) * 0.8, 1, math.sin(a) * 0.8), boyi * 0.75, qalin, qalin * 0.3, 5, 0.22, 0.05)
    return o


def yulgun(urug):
    o = Osimlik(urug, tus=(0.75, 0.5, 0.45))
    for i in range(9):
        a = i / 9 * 6.283 + o.r.uniform(-0.2, 0.2)
        k = V(math.cos(a), 0, math.sin(a))
        q, d = o.yur(k * 0.10 - V(0, 0.1, 0), k * o.r.uniform(0.25, 0.6) + V(0, 1, 0), o.r.uniform(1.5, 2.1), 0.035, 0.012, 6, 0.10, 0.02)
        for j in range(5):
            b = o.r.uniform(0.85, 1.25)
            o.bargla(q[o.r.randint(2, 6)], birlik(d + k * 0.5 + V(o.r.gauss(0, 0.3), 0.2, o.r.gauss(0, 0.3))), b, b * 1.1, 3, 0.15)
    return o


def qamish(urug):
    o = Osimlik(urug)
    for i in range(11):
        a = i * 2.4
        R = 0.75 * math.sqrt(i / 11)
        b = o.r.uniform(0.75, 1.05)
        o.bargla(V(math.cos(a) * R, -0.1, math.sin(a) * R), o.yon(V(0, 1, 0), 0.10), 1.7 * b, 2.9 * b, 6, 0.08)
    return o


def terak(urug):
    o = Osimlik(urug, PO_TERAK)
    q, _ = o.yur(V(0, -0.3, 0), V(0, 1, 0), 12.0, 0.21, 0.04, 9, 0.025, 0.1)
    for i in range(30):
        t = 0.14 + 0.82 * i / 30
        p = q[int(t * 9)] * (1 - (t * 9) % 1) + q[min(int(t * 9) + 1, 9)] * ((t * 9) % 1)
        a = i * 2.4
        k = V(math.cos(a), 0, math.sin(a))
        z, d = o.yur(p, k * 0.55 + V(0, 1, 0), 2.0 * (1.12 - t * 0.75), 0.05 * (1.2 - t), 0.012, 4, 0.05, 0.12)
        for j in range(3):
            b = o.r.uniform(1.25, 1.7) * (1.15 - t * 0.35)
            o.bargla(z[1 + j], birlik(d + k * o.r.uniform(-0.1, 0.8)), b, b * 1.25, 8, 0.06)
    for j in range(4):
        o.bargla(q[-1] - V(0, 0.9, 0), o.yon(V(0, 1, 0), 0.15), 0.95, 1.7, 8, 0.0)
    return o


def daraxt(urug, tana, qalin, shox, uzun, katak, karta, soni, och, po=PO_SAKSOVUL, burama=0.10, tik=0.06, ogish=0.0, osil=0.18):
    """Yoyiq tojli daraxt: tut, jiyda, turang'il."""
    o = Osimlik(urug, po)
    q, d = o.yur(V(0, -0.25, 0), V(ogish, 1, ogish * 0.4), tana, qalin, qalin * 0.72, 5, burama, 0.05)
    for i in range(shox):
        a = i / shox * 6.283 + o.r.uniform(-0.3, 0.3)
        g = och * o.r.uniform(0.5, 1.15)
        k = V(math.cos(a), 0, math.sin(a))
        z, e = o.yur(q[-1] - V(0, 0.12 * (i % 3), 0), V(0, math.cos(g), 0) + k * math.sin(g), uzun * o.r.uniform(0.75, 1.1), qalin * 0.45, qalin * 0.16, 5, burama * 1.4, tik)
        for j in range(3):
            y, f = o.yur(z[2 + j], o.yon(e, o.r.uniform(0.4, 0.9)), uzun * 0.5, qalin * 0.17, qalin * 0.05, 4, burama * 1.6, tik)
            for _ in range(soni):
                b = karta * o.r.uniform(0.8, 1.2)
                o.bargla(y[o.r.randint(1, 4)], o.yon(birlik(f + k * 0.2), o.r.uniform(0.1, 1.0)), b, b, katak, osil)
    return o


def tol(urug):
    """Majnuntol emas, daryo bo'yi toli: yumaloq toj, chetidan shodalar osilib turadi."""
    o = Osimlik(urug)
    q, d = o.yur(V(0, -0.25, 0), V(0.22, 1, 0.05), 2.4, 0.27, 0.19, 5, 0.09, 0.04)
    for i in range(10):
        a = i / 10 * 6.283 + o.r.uniform(-0.25, 0.25)
        k = V(math.cos(a), 0, math.sin(a))
        z, e = o.yur(q[-1] - V(0, 0.1 * (i % 3), 0), k * o.r.uniform(0.35, 1.1) + V(0, 1, 0), o.r.uniform(2.7, 3.8), 0.10, 0.03, 7, 0.09, -0.05)
        for j in range(8):
            p = z[o.r.randint(3, 7)] + V(o.r.gauss(0, 0.35), o.r.gauss(0.15, 0.25), o.r.gauss(0, 0.35))
            u = min(o.r.uniform(1.0, 1.9), p[1] - 1.0)
            o.bargla(p, birlik(V(0, -1, 0) + k * o.r.uniform(0.1, 0.5)), 1.15, u, 7, -0.10)
        for j in range(4):
            o.bargla(z[o.r.randint(4, 7)], o.yon(birlik(e + V(0, 0.5, 0)), 0.7), 1.2, 1.1, 7, 0.35)
    return o


# nomi: (yasash, kartadagi rasm o'lchami metrda: eni = bo'yi, pastki cheti yer ustida)
TURLAR = {
    "oq_saksovul": (lambda: saksovul(3, 2.9, 0.085, 0, 5, 0.95, 0.20), 4.4),
    "qora_saksovul": (lambda: saksovul(8, 3.7, 0.13, 1, 7, 1.10, 0.30, (4, 4)), 5.6),
    "quruq_saksovul": (lambda: quruq(5), 3.6),
    "juzgun": (lambda: tup(6, 2, 7, 1.5, 1.5, 0.75, 0.10, 0.10, 6, 0.028), 2.4),
    "yulgun": (lambda: yulgun(7), 3.4),
    "yantoq": (lambda: tup(8, 4, 7, 0.75, 0.72, 0.85, 0.08, 0.15), 1.2),
    "isiriq": (lambda: tup(9, 5, 7, 0.66, 0.66, 0.80, 0.07, 0.15), 1.1),
    "qamish": (lambda: qamish(10), 3.4),
    "terak": (lambda: terak(11), 14.0),
    "tut": (lambda: daraxt(12, 2.0, 0.27, 9, 2.0, 9, 1.05, 7, 1.05, burama=0.13, tik=0.08), 6.6),
    "tol": (lambda: tol(13), 7.6),
    "jiyda": (lambda: daraxt(14, 1.5, 0.19, 8, 2.0, 10, 1.0, 6, 0.95, burama=0.20, tik=0.03, ogish=0.30), 6.2),
    "turangil": (lambda: daraxt(15, 2.8, 0.30, 9, 2.8, 11, 1.25, 7, 0.90, burama=0.12, tik=0.08), 9.0),
}


@njit(cache=True)
def chiz(P, U, C, T, tex, n, olcham, burchak, rasm, chuq):
    """Yonboshdan ortografik ko'rinish, chuqurlik buferi bilan."""
    c, s = np.cos(burchak), np.sin(burchak)
    H, W = tex.shape[0], tex.shape[1]
    for t in range(len(T)):
        a, b, d = T[t]
        x = np.empty(3); y = np.empty(3); z = np.empty(3)
        for k, i in enumerate((a, b, d)):
            x[k] = ((P[i, 0] * c - P[i, 2] * s) / olcham + 0.5) * n
            y[k] = (1.0 - (P[i, 1] + olcham * 0.02) / olcham) * n
            z[k] = P[i, 0] * s + P[i, 2] * c
        det = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(det) < 1e-9:
            continue
        for py in range(max(int(y.min()), 0), min(int(y.max()) + 2, n)):
            for px in range(max(int(x.min()), 0), min(int(x.max()) + 2, n)):
                l0 = ((y[1] - y[2]) * (px + 0.5 - x[2]) + (x[2] - x[1]) * (py + 0.5 - y[2])) / det
                l1 = ((y[2] - y[0]) * (px + 0.5 - x[2]) + (x[0] - x[2]) * (py + 0.5 - y[2])) / det
                l2 = 1 - l0 - l1
                if l0 < 0 or l1 < 0 or l2 < 0:
                    continue
                zz = l0 * z[0] + l1 * z[1] + l2 * z[2]
                if zz <= chuq[py, px]:
                    continue
                u = l0 * U[a, 0] + l1 * U[b, 0] + l2 * U[d, 0]
                v = l0 * U[a, 1] + l1 * U[b, 1] + l2 * U[d, 1]
                q = tex[min(int(v * H), H - 1), min(int(u * W), W - 1)]
                if q[3] < 0.45:
                    continue
                chuq[py, px] = zz
                soya = l0 * C[a, 0] + l1 * C[b, 0] + l2 * C[d, 0]
                for k in range(3):
                    rasm[py, px, k] = q[k] * soya ** 0.4545  # soya chiziqli yorug'likda, rasm sRGB da
                rasm[py, px, 3] = 1.0


def main():
    tex = np.asarray(Image.open(f"{CHIQ}/barg.png").convert("RGBA")).astype(float) / 255
    torlar, SS, K = [], 4, 256
    varaq = np.zeros((4 * K, 8 * K, 4))
    malumot = {}
    for i, (nom, (yasa, olcham)) in enumerate(TURLAR.items()):
        o = yasa()
        boy, yengil = o.tor(True), o.tor(False)
        torlar += [(nom, *boy), (nom + "_yengil", *yengil)]
        for k in range(2):
            n = K * SS
            rasm, chuq = np.zeros((n, n, 4)), np.full((n, n), -1e9)
            chiz(boy[0], boy[2], boy[3], boy[4], tex, n, olcham, k * 1.7, rasm, chuq)
            q = rasm.reshape(K, SS, K, SS, 4)
            al = q[..., 3:].sum((1, 3))
            rang = q[..., :3].sum((1, 3)) / np.maximum(al, 1)
            j = i * 2 + k
            varaq[j // 8 * K:(j // 8 + 1) * K, j % 8 * K:(j % 8 + 1) * K] = np.dstack([rang, al / SS / SS])
        malumot[nom] = {"olcham": olcham}
        chet = np.abs(boy[0][:, [0, 2]]).max()
        print(f"{nom:15s} {len(boy[4]):5d} / {len(yengil[4]):4d} uchburchak, baland {boy[0][:, 1].max():.1f} m, yarim eni {chet:.1f}, karta {olcham}")
    Image.fromarray((np.clip(varaq, 0, 1) * 255).astype("u1")).save(f"{CHIQ}/karta.png", optimize=True)
    yoz(f"{CHIQ}/osimlik.glb", torlar)
    print("osimlik.glb", os.path.getsize(f"{CHIQ}/osimlik.glb") // 1024, "KB, karta.png", os.path.getsize(f"{CHIQ}/karta.png") // 1024, "KB")
    print(json.dumps(malumot))


main()
