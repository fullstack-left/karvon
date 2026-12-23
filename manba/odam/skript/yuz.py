"""Yuz va panja bo'yog'i: hammasi formuladan, andoza yuz joylari (Q, sm) bo'yicha."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd

import asos
from bosh import soqol_niqob
from boyoq import ara, r
from tor import egri, shovqin, zina  # noqa

QUTI = (0.640, 1.0, 0.146, 0.822)  # bosh oroli UV chegarasi
BQUTI = (0.222, 0.542, 0.850, 0.976)  # bo'yin
QQUTI = {"L": (0.560, 0.770, 0.0, 0.205)}


def buk(s, k=0.9):
    return s * (1 + k) / (1 + k * np.abs(s))


def bosh_uv(u, joy):
    """MakeHuman UV -> bosh to'rtburchagi (piksel). Yuz o'rtasiga ko'proq joy."""
    x0, y0, w, h = joy
    s = buk((u[:, 1] - 0.484) / 0.338)
    t = (u[:, 0] - QUTI[0]) / (QUTI[1] - QUTI[0])
    t = np.clip((t - 0.10) / 0.90, 0, 1)
    return np.stack([x0 + 1 + (s * 0.5 + 0.5) * (w - 2), y0 + 1 + t * (h - 2)], 1)


def quti_uv(u, q, joy, ag=False):
    x0, y0, w, h = joy
    a, b = (u[:, 0] - q[0]) / (q[1] - q[0]), (u[:, 1] - q[2]) / (q[3] - q[2])
    return np.stack([x0 + 1 + np.clip(a, 0, 1) * (w - 2), y0 + 1 + np.clip(1 - b, 0, 1) * (h - 2)], 1)


def niqob(nom):
    k = "n_" + nom
    if k not in asos._kesh:
        asos._kesh[k] = np.asarray(Image.open(f"{asos.MB}/textures/{nom}.jpg").convert("L"), "f4") / 255
    return asos._kesh[k]


def yuz_rang(Q, N, uv, c, urug=1, tur=None):
    """Q (h,w,3) sm, N normal, uv MakeHuman UV. Qaytaradi: rang, balandlik (metr), g'adir-budurlik.
    c: teri, lab, soch, soqol, soqol_kuch, soqol_oq, qosh (qalinlik), qosh_bal, qosh_egri, qari, kuygan, ayol, qizil, chandiq, xol, koz_ost."""
    h, w = Q.shape[:2]
    xs, x, y, z = Q[..., 0], np.abs(Q[..., 0]), Q[..., 1], Q[..., 2]
    e = lambda cx, cy, rx, ry: np.exp(-(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2))
    old = zina(1, 4, z)
    teri = r(c["teri"])
    ayol, qa, ku = bool(c.get("ayol")), c.get("qari", 0), c.get("kuygan", 0)
    o = np.ones((h, w, 3)) * teri
    B = np.zeros((h, w))
    G = np.full((h, w), 0.60)
    qiz = np.array([1.05, 0.80, 0.74])
    soya = teri * np.array([0.62, 0.46, 0.40])

    def chiz(o, m, k, chuq):
        """Ajin: rangda to'q, relyefda chuqur."""
        B[...] -= m * chuq * 0.001
        return ara(o, soya, np.clip(m * k, 0, 1))

    # teri tusi: qon tomir, oftob, dog'lar
    o = ara(o, teri * qiz, np.clip(0.38 * e(3.9, 73.3, 1.9, 1.7) * old + 0.42 * e(0, 73.0, 1.4, 1.2) * old + 0.6 * zina(6.3, 7.6, x) * (y < 78.5), 0, 1) * c.get("qizil", 1.0))
    if ku:  # yuz qoraygan, burun va yonoq qizargan
        o = o * (1 - ku * np.array([0.10, 0.15, 0.18]) * (zina(80.5, 78, y) * old)[..., None])
        o = ara(o, teri * np.array([0.96, 0.74, 0.64]), ku * 0.40 * np.clip(e(3.6, 74.4, 1.9, 1.3) + e(0, 73.6, 1.3, 1.6), 0, 1) * old)
    dog = shovqin(h, w, 16, 16, urug + 11) * 0.5 + shovqin(h, w, 5, 5, urug + 12) * 0.5
    o = o * (1 + dog[..., None] * np.array([0.012, 0.022, 0.026]) * (1 + 1.2 * ku + 0.8 * qa))
    o = ara(o, teri * np.array([1.05, 1.03, 0.97]), 0.5 * e(0, 80, 3.5, 2.2) * old)
    o = ara(o, teri * np.array([1.12, 1.08, 1.02]), (0.55 * e(0, 74.5, 0.45, 2.2) + 0.45 * e(4.2, 74.9, 1.2, 0.7) + 0.3 * e(0, 67.0, 1.2, 0.8)) * old)
    o = o * (1 + 0.10 * N[..., 1:2] + 0.05 * (N[..., 2:3] - 0.5))
    G -= 0.12 * np.clip(e(0, 74.5, 1.2, 3.2) + e(0, 80, 3.0, 1.8), 0, 1) * old
    # ko'z atrofi
    yu = egri(x, (1.7, 76.25), (1.95, 76.45), (2.5, 76.92), (3.1, 77.08), (3.8, 77.0), (4.4, 76.68), (4.75, 76.5))
    yl = egri(x, (1.7, 76.25), (2.0, 76.20), (2.6, 76.05), (3.1, 76.02), (3.8, 76.15), (4.4, 76.5), (4.7, 76.5))
    oraliq = zina(1.55, 1.9, x) * zina(4.95, 4.45, x) * old
    to = r(c.get("soch", "#1c1410")) if not c.get("kiprik_rang") else r(c["kiprik_rang"])
    o = chiz(o, oraliq * np.exp(-((y - yu - 0.42) / 0.15) ** 2), 0.50, 0.35)                   # qovoq burmasi
    o = ara(o, soya, 0.40 * e(1.55, 77.0, 0.75, 0.8) * old + (0.22 + c.get("koz_ost", 0) * 0.25) * e(3.1, 77.5, 1.9, 0.5) * old)
    o = chiz(o, oraliq * np.exp(-((y - yl + 0.55) / 0.20) ** 2), 0.20 + 0.3 * qa + 0.3 * c.get("koz_ost", 0), 0.15 + 0.5 * qa)
    o = ara(o, soya, c.get("koz_ost", 0) * 0.45 * e(3.0, 75.2, 1.3, 0.55) * old)
    kip = zina(1.7, 2.6, x) * (1.25 if ayol else 1.0)
    o = ara(o, to * 0.8, np.clip(0.95 * kip * oraliq * zina(-0.12, 0.0, y - yu) * zina(0.15 if ayol else 0.10, 0.03, y - yu), 0, 1))
    o = ara(o, to * 1.2, 0.40 * oraliq * zina(-0.20, -0.05, y - yl) * zina(0.10, 0.0, y - yl))
    o = ara(o, teri * np.array([1.05, 0.72, 0.66]), 0.6 * e(1.86, 76.3, 0.22, 0.18) * old)     # ko'z ichki burchagi
    if ayol and c.get("surma", 1):  # surma: ko'z chetida ingichka chiziq
        o = ara(o, to * 0.8, 0.8 * c.get("surma", 1) * zina(4.3, 4.5, x) * zina(5.15, 4.6, x) * np.exp(-((y - 76.72 - (x - 4.4) * 0.35) / 0.10) ** 2) * old)
    # qosh: tolalar burchak bilan
    q, qb, qe = c.get("qosh", 1.0), c.get("qosh_bal", 0.0), c.get("qosh_egri", 1.0)
    yb = 78.15 + qb + qe * (egri(x, (1.1, 77.95), (2.0, 78.25), (3.4, 78.72), (4.4, 78.55), (5.4, 77.95)) - 78.15)
    en = egri(x, (1.1, 0.40), (1.8, 0.46), (3.2, 0.40), (4.4, 0.26), (5.4, 0.06)) * q
    tola = shovqin(h, w, 0.9, 0.9, urug + 3) * 0.26 + shovqin(h, w, 2.8, 0.9, urug + 4, False, 0.5) * 0.24
    ix = c.get("qosh_ich", 0.95)
    m = zina(1.25, 0.45, np.abs(y - yb) / en + tola) * zina(ix, ix + 0.55, x) * zina(5.5, 4.9, x) * old
    qr = r(c.get("qosh_rang", c.get("soch", "#1c1410")))
    o = ara(o, qr * (1.15 + 0.25 * np.clip(tola, -1, 1))[..., None], 0.84 * m)
    B += m * (0.00025 + 0.0002 * tola)
    # lab
    u_, v_ = np.clip((uv[..., 0] * 2047).astype(int), 0, 2047), np.clip(((1 - uv[..., 1]) * 2047).astype(int), 0, 2047)
    L = np.clip(nd.gaussian_filter(niqob("mpfb_lips"), 3)[v_, u_], 0, 1) * old
    lab = r(c.get("lab", "#a35a4a"))
    tik = shovqin(h, w, 6, 0.9, urug + 13)
    o = ara(o, lab * (1 + 0.05 * tik + 0.20 * (y < 69.4) * np.exp(-((y - 68.95) / 0.35) ** 2))[..., None], L * c.get("lab_kuch", 0.92 if ayol else 0.58))
    B += L * tik * 0.00007
    G = G * (1 - L) + L * 0.42
    o = ara(o, lab * 0.35, 0.72 * np.exp(-((y - 69.58 - 0.05 * np.cos(x * 1.6)) / 0.065) ** 2) * zina(2.45, 2.0, x) * old)
    o = ara(o, soya, 0.35 * e(0, 67.95, 1.1, 0.30) * old + 0.30 * e(2.65, 69.55, 0.28, 0.35) * old)
    # burun teshigi va qanoti
    o = ara(o, soya * 0.45, zina(0.35, 0.75, -N[..., 1]) * np.exp(-(((x - 0.72) / 0.42) ** 2 + ((y - 71.95) / 0.5) ** 2)) * (z > 11) * 0.9)
    o = chiz(o, np.exp(-(((x - 1.75) / 0.20) ** 2 + ((y - 72.7) / 0.7) ** 2)) * old, 0.35, 0.3)
    # yosh belgilari
    q1 = max(qa, 0.10)
    o = chiz(o, np.exp(-((x - egri(y, (68.6, 3.0), (70.5, 2.75), (72.6, 1.95))) / 0.15) ** 2) * zina(68.3, 69.2, y) * zina(72.9, 72.2, y) * old, q1 * 0.60, q1 * 1.1)
    if qa:
        tb = 0.06 * shovqin(h, w, 9, 9, urug + 14)
        for k in range(5):
            o = chiz(o, np.exp(-((y - 76.55 - (k - 2) * (0.16 + (x - 4.7) * 0.42) + tb) / 0.055) ** 2) * zina(4.75, 5.1, x) * zina(6.7 - 0.2 * abs(k - 2), 5.5, x) * old, qa * 0.42, qa * 0.6)
        for k in range(4):
            o = chiz(o, np.exp(-((y - 79.5 - k * 0.72 - 0.14 * np.sin(x * 1.3 + k) - tb * 1.5) / 0.075) ** 2) * zina(4.8 - 0.3 * k, 3.0, x) * old, qa * 0.40, qa * 0.8)
        for k in (0.36, 0.62):
            o = chiz(o, np.exp(-((x - k - tb) / 0.075) ** 2) * zina(77.0, 77.7, y) * zina(79.5, 78.6, y) * old, qa * 0.42, qa * 0.8)
        for k in range(3):  # yonoqdagi mayda ajin
            o = chiz(o, np.exp(-((x - egri(y, (67.0, 4.3), (71.0, 4.6), (74.0, 5.4)) - 0.42 * k - tb) / 0.06) ** 2) * zina(67.0, 68.6, y) * zina(74.2, 72.6, y) * old, qa * 0.22, qa * 0.5)
        o = chiz(o, np.exp(-((x - egri(y, (66.0, 3.0), (69.0, 2.55))) / 0.13) ** 2) * zina(65.8, 66.6, y) * zina(69.4, 68.8, y) * old, qa * 0.35, qa * 0.7)
        do = np.clip(shovqin(h, w, 4, 4, urug + 15) - 2.1, 0, 1) * old
        o = ara(o, teri * np.array([0.70, 0.52, 0.42]), do * qa * 0.6)
    for (x0, y0), (x1, y1), en_ in c.get("chandiq", ()):  # chandiq: oqish chiziq, cheti qizg'ish
        t = np.clip(((xs - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1)
        d = np.hypot(xs - x0 - t * (x1 - x0) - 0.10 * np.sin(t * 9), y - y0 - t * (y1 - y0)) / (en_ * (0.55 + 0.45 * np.sin(np.pi * np.clip(t, 0.05, 0.95))))
        o = ara(o, teri * np.array([0.92, 0.60, 0.54]), 0.75 * np.exp(-(d / 1.7) ** 2) * old)
        o = ara(o, teri * np.array([1.16, 1.02, 0.96]), 0.85 * np.exp(-(d / 0.75) ** 2) * old)
        B += 0.0007 * np.exp(-(d / 0.9) ** 2) - 0.0005 * np.exp(-((d - 1.7) / 0.6) ** 2)
    for x0, y0, rr in c.get("xol", ()):
        o = ara(o, teri * np.array([0.35, 0.24, 0.20]), 0.85 * np.exp(-(np.hypot(xs - x0, y - y0) / rr) ** 4) * old)
    # g'ovaklar
    gv = shovqin(h, w, 1.1, 1.1, urug + 16)
    B += gv * 0.000035 * (1 + 0.8 * np.clip(e(0, 73.5, 2.0, 2.0) + e(3.5, 73.5, 2.0, 1.8), 0, 1)) * (0.7 if ayol else 1.0) * (1 - L)
    # soch va soqol
    hl = egri(z, (-7, 70.5), (-1, 72.5), (3.0, 77.0), (5.0, 78.2), (7.0, 80.6), (9.0, 82.0), (14.0, 82.8))
    if ayol:  # ayolda soch chakka va peshonadan pastroq boshlanadi
        hl = egri(z, (-7, 69.5), (-1, 71.0), (3.0, 74.5), (5.5, 75.6), (7.5, 77.8), (9.5, 80.2), (14.0, 81.6))
    tl = shovqin(h, w, 1.0, 1.0, urug + 6) * 0.25
    qul = zina(6.75, 7.05, x) * (y < 78.6) * (y > 71.2) * (z < 5.5) * (z > -1.5)
    m = zina(-0.35, 0.45, y - hl + tl) * (1 - qul)
    if c.get("sochsiz"):
        m = m * 0
    sr = r(c.get("soch", "#1c1410"))
    tk = shovqin(h, w, 5, 0.9, urug + 7)
    toq = 1 + 0.16 * tk[..., None]
    o = ara(o, sr * toq * 1.15, 0.94 * m)
    B += m * tk * 0.0002
    sk_ = c.get("soqol_kuch", 0)
    if sk_:
        b = soqol_niqob(Q.reshape(-1, 3), tur).reshape(h, w)
        siy = c.get("siyrak", 0.0)  # 0 zich, 1 siyrak (teri ko'rinadi)
        nq = shovqin(h, w, 2.0, 0.8, urug + 8, False, 0.25)
        k = np.clip(b * 1.25 + (nq * 0.22 - 0.05) * (b > 0.02) * (b < 0.9), 0, 1)
        if siy:  # siyrak: yumshoq soya ustida ayrim tolalar
            ing = zina(0.2, 1.5, shovqin(h, w, 1.5, 0.55, urug + 18, False, 0.3))
            k = np.clip(b * 1.1, 0, 1) * ((1 - siy) + siy * (0.42 + 0.50 * ing))
        rg = r(c.get("soqol", c.get("soch", "#1c1410"))) * toq * 1.1
        if c.get("soqol_oq"):
            oq = np.clip(shovqin(h, w, 7, 1.0, urug + 17) * 0.55 + c["soqol_oq"] + 0.35 * e(0, 66.5, 1.6, 1.8), 0, 1)
            rg = ara(rg, r("#b9b2a8") * toq, oq)
        o = ara(o, rg, np.clip(k * sk_, 0, 0.96))
        B += k * sk_ * (0.0004 + 0.00035 * nq)
        G = G * (1 - k * sk_) + 0.72 * k * sk_
    n = shovqin(h, w, 9, 9, urug + 9)[..., None] * 0.018 + shovqin(h, w, 1.0, 1.0, urug + 10)[..., None] * 0.012
    return np.clip(o * (1 + n), 0, 1), nd.gaussian_filter(B, 0.6), np.clip(G, 0.2, 1)


def ogiz_rang(w, h, qari=0):
    """Og'iz ichi: tish qatori, milk, qorong'i chuqur."""
    y, x = np.mgrid[0:h, 0:w]
    x, y = (x + 0.5) / w * 2 - 1, (y + 0.5) / h
    o = ara(np.ones((h, w, 3)) * r("#2a0f0c"), r("#5a231d"), zina(0.75, 1.0, y) * 0.8)
    tish = zina(0.20, 0.24, y) * zina(0.44 - 0.05 * np.abs(x), 0.41 - 0.05 * np.abs(x), y) * zina(0.80, 0.62, np.abs(x))
    tr = r("#c9bca2") * (1 - 0.12 * qari)
    oraliq = np.exp(-((np.abs(np.mod(x * 4.2 + 0.5, 1) - 0.5) - 0.5) / 0.05) ** 2)
    o = ara(o, r("#7a3a33"), zina(0.24, 0.20, y) * zina(0.05, 0.12, y))
    return np.clip(ara(o, tr * (1 - 0.35 * np.abs(x))[..., None] * (1 - 0.45 * oraliq)[..., None], tish), 0, 1)


def kozlar(w=72, qorachiq="#4a2c17", urug=1):
    """Ko'z olmasi (oldidan tekis proyeksiya)."""
    y, x = np.mgrid[0:w, 0:w]
    x, y = (x + 0.5) / w * 2 - 1, (y + 0.5) / w * 2 - 1
    d, a = np.hypot(x, y), np.arctan2(y, x)
    o = np.ones((w, w, 3)) * r("#e9dfd3")
    o = ara(o, r("#c99a86"), zina(0.55, 1.0, d) * 0.7)
    R = 0.52
    ir = r(qorachiq) * (0.75 + 0.75 * zina(R, 0.2, d) * (0.8 + 0.2 * np.sin(a * 17)))[..., None]
    ir = ir * (1 + 0.55 * zina(0, 0.4, y))[..., None]  # pastdan yorug'
    o = ara(o, ir, zina(R + 0.03, R - 0.03, d))
    o = ara(o, r("#140c08"), zina(0.05, 0.0, np.abs(d - R) - 0.035) * 0.85)
    o = ara(o, r("#0b0705"), zina(0.25, 0.20, d))
    o = o * (1 - 0.55 * zina(-0.05, -0.42, y))[..., None]  # qovoq soyasi
    o = ara(o, np.array([1, 1, 1.0]), zina(0.115, 0.07, np.hypot(x + 0.17, y + 0.17)))
    return np.clip(o, 0, 1)


def qol_rang(N, uv, teri, qari=0):
    """Panja: rang va relyef (tirnoq, bo'g'im burmalari)."""
    t = r(teri)
    h, w = N.shape[:2]
    o = np.ones(N.shape) * t * (1 + 0.08 * N[..., 1:2])
    u_, v_ = np.clip((uv[..., 0] * 2047).astype(int), 0, 2047), np.clip(((1 - uv[..., 1]) * 2047).astype(int), 0, 2047)
    m = niqob("mpfb_fingernails")[v_, u_]
    n = shovqin(h, w, 1.2, 1.2, 5)
    b = shovqin(h, w, 5, 5, 6)
    o = o * (1 + b[..., None] * np.array([0.015, 0.03, 0.035]) + 0.015 * n[..., None])
    return np.clip(ara(o, t * np.array([1.12, 0.98, 0.95]), m * 0.8), 0, 1), n * 0.00006 * (1 + qari) * (1 - m) + m * 0.0004
