"""O'simlik kartalari: novda, barg, o't tupi va po'stloq rasmlari -> game/assets/tabiat/barg.png (4 x 5 katak, 512 nuqtadan).

  python3 manba/tabiat/barg.py      (cairocffi, numpy, pillow)

Har katakda novda pastdan (o'rtasidan) tepaga o'sadi. Ranglar aprel oxiri: Buxoro atrofida cho'l ko'm-ko'k payti.
Kataklar tartibi osimlik.py va plant.gdshaderinc dagi bilan bir xil.
"""
import math
import os
import random

import cairocffi as cairo
import numpy as np
from PIL import Image

K = 512
USTUN, QATOR = 4, 5
CHIQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "game", "assets", "tabiat", "barg.png")
yuza = cairo.ImageSurface(cairo.FORMAT_ARGB32, K * USTUN, K * QATOR)
c = cairo.Context(yuza)
c.set_line_cap(cairo.LINE_CAP_ROUND)
c.set_line_join(cairo.LINE_JOIN_ROUND)
r = random.Random(11)
U = math.pi / 2  # tik tepaga


def rgb(q):
    return tuple(int(q[i:i + 2], 16) / 255 for i in (0, 2, 4))


def ara(a, b, t):
    t = min(max(t, 0), 1)
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def xira(q, k):
    return tuple(min(p * k, 1) for p in q)


def yur(x, y, a, uzun, bukil=0.0, tebran=0.0, n=8):
    """Egri chiziq nuqtalari. a: burchak (radian, tepaga U), bukil: har qadamda buriladi."""
    q = [(x, y, a)]
    for _ in range(n):
        x += math.cos(a) * uzun / n
        y -= math.sin(a) * uzun / n
        a += bukil / n + r.gauss(0, tebran)
        q.append((x, y, a))
    return q


def chiz(q, qalin, rang, uch=0.35):
    """Uchiga ingichkalashgan novda."""
    n = len(q) - 1
    for i in range(n):
        c.set_source_rgb(*rang)
        c.set_line_width(max(qalin * (1 - (1 - uch) * i / n), 0.8))
        c.move_to(*q[i][:2])
        c.line_to(*q[i + 1][:2])
        c.stroke()


def barg(x, y, a, uzun, eni, rang, tomir=True):
    """Bitta barg: a yo'nalishida."""
    c.save()
    c.translate(x, y)
    c.rotate(-a)
    c.move_to(0, 0)
    c.curve_to(uzun * 0.25, -eni * 0.62, uzun * 0.7, -eni * 0.45, uzun, 0)
    c.curve_to(uzun * 0.7, eni * 0.45, uzun * 0.25, eni * 0.62, 0, 0)
    c.set_source_rgb(*rang)
    c.fill()
    if tomir and eni > 5:
        c.set_source_rgb(*xira(rang, 1.22))
        c.set_line_width(1.0)
        c.move_to(uzun * 0.08, 0)
        c.line_to(uzun * 0.9, 0)
        c.stroke()
    c.restore()


def katak(i, chizma, *a):
    c.save()
    ox, oy = i % USTUN * K, i // USTUN * K
    c.rectangle(ox + 3, oy + 3, K - 6, K - 6)
    c.clip()
    c.translate(ox + K / 2, oy + K - 6)
    chizma(*a)
    c.restore()


def novdalar(soni, uzun, yoy, bukil=0.0, bosh=0.0, tebran=0.05):
    """Pastdan yoyilgan asosiy novdalar: [(nuqtalar, uzoqlik 0..1)]"""
    chiq = []
    for i in range(soni):
        a = U + (i / max(soni - 1, 1) - 0.5) * yoy + r.gauss(0, 0.06)
        chiq.append(yur(r.gauss(0, 4), -bosh, a, uzun * r.uniform(0.75, 1.0) * (1 - 0.15 * abs(a - U)), bukil * (U - a), tebran, 12))
    return chiq


def saksovul(past, tepa, soni, osilish, zich):
    """Ingichka bo'g'imli yashil novdachalar, uchi osilib turadi."""
    asos = novdalar(6, 370, 1.45, 0.4)
    for q in asos:
        chiz(q, 9, rgb("6f6354"), 0.3)
    ish = []
    for q in asos:
        for k in range(soni):
            i = r.randint(3, len(q) - 1)
            ish.append((q[i], i / len(q)))
    r.shuffle(ish)
    n = len(ish)
    for j, ((x, y, a), t) in enumerate(ish):
        b = a + r.uniform(-1.3, 1.3)
        q = yur(x, y, b, r.uniform(50, 125) * zich, -osilish * math.cos(b) * r.uniform(0.6, 1.4), 0.10, 6)
        rang = ara(past, tepa, 0.75 * j / n + r.uniform(-0.05, 0.3))
        chiz(q, r.uniform(3.2, 4.8), rang, 0.5)
        for p in q[2:]:
            if r.random() < 0.45:
                chiz(yur(p[0], p[1], p[2] + r.choice((-0.7, 0.7)), r.uniform(14, 34), 0, 0.08, 3), 2.6, xira(rang, 1.07), 0.5)


def juzgun():
    """Tirsakli qizg'ish novda, siyrak nina va tukli qizil mevalar."""
    uchlar = []

    def shox(x, y, a, u, q, d):
        for _ in range(3):
            z = yur(x, y, a, u / 3, 0, 0, 1)
            chiz(z, q, ara(rgb("7a4b38"), rgb("c4a48c"), r.uniform(0.2, 0.9)), 0.85)
            x, y = z[-1][:2]
            a += r.choice((-1, 1)) * r.uniform(0.25, 0.55)
            q *= 0.86
            uchlar.append((x, y, a, d))
        if d:
            for _ in range(r.randint(2, 3)):
                shox(x, y, a + r.uniform(-0.8, 0.8), u * r.uniform(0.6, 0.85), q * 0.8, d - 1)

    for a in (0.95, 1.35, 1.75, 2.2):
        shox(r.gauss(0, 6), 0, a, 158, 8, 3)
    r.shuffle(uchlar)
    for x, y, a, d in uchlar:
        if d < 3:
            for _ in range(3):
                chiz(yur(x, y, a + r.uniform(-1.0, 1.0), r.uniform(26, 62), 0.2, 0.06, 4), 2.6, ara(rgb("6d7a3c"), rgb("a9ad66"), r.random()), 0.5)
    for x, y, a, d in uchlar:
        if d < 2 and r.random() < 0.42:
            rang = ara(rgb("a83a2c"), rgb("e08a5c"), r.random())
            for _ in range(16):
                b = r.uniform(0, 2 * math.pi)
                chiz([(x, y, 0), (x + math.cos(b) * 9, y + math.sin(b) * 9, 0)], 1.8, xira(rang, r.uniform(0.8, 1.15)), 0.6)


def yulgun():
    """Patsimon ko'kish-yashil novda, uchida pushti gul boshoqlari."""
    asos = novdalar(8, 430, 1.5, -0.35)
    ish = [(q[r.randint(2, 12)], r.random()) for q in asos for _ in range(26)]
    for q in asos:
        chiz(q, 6, rgb("6b3b34"), 0.3)
    for j, ((x, y, a), t) in enumerate(ish):
        b = a + r.uniform(-0.8, 0.8)
        u = r.uniform(60, 120)
        q = yur(x, y, b, u, -0.4 * math.cos(b), 0.05, 9)
        rang = ara(rgb("55704a"), rgb("9db184"), j / len(ish) * 0.8 + r.uniform(-0.1, 0.3))
        chiz(q, 3, rang, 0.6)
        for p in q[1:]:
            for s in (-1, 1):
                chiz(yur(p[0], p[1], p[2] + s * 0.7, r.uniform(8, 17), 0, 0, 1), 2.4, xira(rang, r.uniform(0.9, 1.12)), 0.6)
    for q in asos:
        for i in range(6, 13):
            for _ in range(3):
                x, y, a = q[i]
                b = a + r.uniform(-0.75, 0.75)
                z = yur(x, y, b, r.uniform(38, 74), -0.3 * math.cos(b), 0.04, 12)
                t = r.random()
                for p in z:
                    for _ in range(4):
                        c.set_source_rgb(*ara(rgb("a9587a"), rgb("ebb9c6"), t * 0.5 + r.random() * 0.6))
                        c.arc(p[0] + r.gauss(0, 3.4), p[1] + r.gauss(0, 3.4), r.uniform(2.0, 3.6), 0, 7)
                        c.fill()


def yantoq():
    asos = novdalar(13, 330, 2.7, 0.25, 0, 0.05)
    ish = []
    for q in asos:
        chiz(q, 5, rgb("5c7031"), 0.4)
        ish += [(p, 0) for p in q[2:]] * 2
    r.shuffle(ish)
    for j, ((x, y, a), _) in enumerate(ish):
        t = j / len(ish)
        rang = ara(rgb("4c6029"), rgb("a3ad5a"), t * 0.8 + r.uniform(-0.1, 0.25))
        b = a + r.choice((-1, 1)) * r.uniform(0.5, 1.1)
        q = yur(x, y, b, r.uniform(38, 84), 0, 0.05, 6)
        chiz(q, 3.0, rang, 0.4)
        for p in q[1:]:
            s = r.choice((-1, 1))
            chiz(yur(p[0], p[1], p[2] + s * 1.1, r.uniform(9, 17), 0, 0, 1), 1.8, ara(rang, rgb("d8c88a"), 0.55), 0.3)  # tikan
            if r.random() < 0.6:
                barg(p[0], p[1], p[2] - s * 0.9, r.uniform(11, 18), r.uniform(6, 9), xira(rang, r.uniform(0.95, 1.2)), False)
    for _ in range(26):
        (x, y, a), _ = r.choice(ish[len(ish) // 2:])
        c.set_source_rgb(*ara(rgb("a8405a"), rgb("d87f94"), r.random()))
        c.arc(x + r.gauss(0, 14), y + r.gauss(0, 14), 3.4, 0, 7)
        c.fill()


def isiriq():
    asos = novdalar(11, 300, 2.4, 0.2, 0, 0.04)
    ish = [p for q in asos for p in q[2:] for _ in range(3)]
    r.shuffle(ish)
    for q in asos:
        chiz(q, 5, rgb("5f7a34"), 0.5)
    for j, (x, y, a) in enumerate(ish):
        rang = ara(rgb("3f5c26"), rgb("93ab52"), j / len(ish) * 0.85 + r.uniform(-0.1, 0.2))
        b = a + r.uniform(-1.2, 1.2)
        for k in range(5):  # bo'lak-bo'lak barg
            barg(x, y, b + (k - 2) * 0.32, r.uniform(26, 46), 5.2, xira(rang, r.uniform(0.92, 1.1)), False)
    for _ in range(26):
        x, y, a = r.choice(ish)
        if y > -110:
            continue
        x, y = x + r.gauss(0, 10), y - 10
        for k in range(5):
            barg(x, y, k * 1.2566 + r.uniform(-0.1, 0.1), 12, 8.5, xira(rgb("f2eedc"), r.uniform(0.92, 1.0)), False)
        c.set_source_rgb(*rgb("d9b850"))
        c.arc(x, y, 2.8, 0, 7)
        c.fill()


def qamish():
    ish = sorted((r.random(), r.gauss(0, 62)) for _ in range(30))
    for t, x in ish:
        quruq = r.random() < 0.55
        past, tepa = (rgb("8b7443"), rgb("d3bd84")) if quruq else (rgb("44602a"), rgb("8ca451"))
        rang = ara(past, tepa, t * 0.7 + r.uniform(0, 0.3))
        a = U + r.gauss(0, 0.07)
        q = yur(x, 0, a, r.uniform(330, 470), r.gauss(0, 0.12), 0.01, 14)
        chiz(q, 5, rang, 0.45)
        for i in range(3, 13):
            if r.random() < 0.55:
                s = r.choice((-1, 1))
                z = yur(q[i][0], q[i][1], q[i][2] + s * r.uniform(0.35, 0.7), r.uniform(70, 150), -s * r.uniform(-0.3, 0.7), 0.02, 9)
                chiz(z, 7.0, xira(rang, r.uniform(0.9, 1.12)), 0.1)
        if quruq and r.random() < 0.75:
            x2, y2, a2 = q[-1]
            for _ in range(46):
                g = r.random()
                chiz(yur(x2 + math.cos(a2) * g * 40, y2 - math.sin(a2) * g * 40 + 34, a2 + r.uniform(-0.55, 0.35), r.uniform(16, 40), -0.4, 0, 3), 2.2,
                     ara(rgb("8c6a4a"), rgb("d8bd96"), r.random()), 0.4)


def shoxbarg(soni, yoy, uzun, past, tepa, bu, be, bogich="6b5a44", osilish=0.0, juft=1, tarqoq=1.0, siyrak=0.45):
    """Daraxt novdasi: barglar ikki tomonda. bu, be: barg bo'yi va eni."""
    asos = novdalar(soni, uzun, yoy, 0.2)
    ish = []
    for q in asos:
        chiz(q, 6, rgb(bogich), 0.3)
        for i in range(2, 13):
            for s in (-1, 1):
                x, y, a = q[i]
                z = yur(x, y, a + s * r.uniform(0.4, 0.9), r.uniform(50, 105) * (1.15 - i / 18), -osilish * math.cos(a + s), 0.05, 6)
                chiz(z, 2.6, rgb(bogich), 0.5)
                ish += [(p, s2) for p in z[1:] for s2 in (-1, 1) if r.random() > siyrak] * juft
    r.shuffle(ish)
    for j, ((x, y, a), s) in enumerate(ish):
        t = j / len(ish)
        rang = xira(ara(past, tepa, t * 0.9 + r.uniform(-0.15, 0.25)), 0.62 + 0.45 * min(t * 1.6, 1))
        barg(x, y, a + s * r.uniform(0.3, 1.2) * tarqoq - osilish * 0.2, bu * r.uniform(0.7, 1.1), be * r.uniform(0.75, 1.1), rang)


def tol():
    """Osilgan shoda: karta tepaga qarab chiziladi, daraxtda pastga osiladi."""
    for k in r.sample(range(34), 34):
        q = yur((k % 17 - 8) * 25 + r.gauss(0, 10), 0, U + r.gauss(0, 0.06), r.uniform(230, 490), r.gauss(0, 0.12), 0.015, 22)
        chiz(q, 3, rgb("7d7a3e"), 0.4)
        t = r.random()
        for p in q[1:]:
            for s in (-1, 1):
                barg(p[0], p[1], p[2] + s * r.uniform(0.25, 0.6), r.uniform(30, 46), r.uniform(6, 9),
                     ara(rgb("4e6428"), rgb("adbb66"), t * 0.7 + r.uniform(-0.05, 0.3)))


def ot(soni, baland, yon, past, tepa, qalin, tarqoq=26, bukil=0.5, bosh=None, boshuzun=30, boshsoni=0.35):
    ish = sorted(r.random() for _ in range(soni))
    for t in ish:
        a = U + r.gauss(0, yon)
        q = yur(r.gauss(0, tarqoq), 0, a, baland * r.uniform(0.55, 1.0), -bukil * math.cos(a) * r.uniform(0.5, 1.6), 0.015, 10)
        rang = ara(past, tepa, t * 0.75 + r.uniform(-0.05, 0.25))
        chiz(q, qalin * r.uniform(0.7, 1.2), rang, 0.12)
        if bosh and r.random() < boshsoni:
            x, y, b = q[-1]
            for _ in range(10):
                chiz(yur(x, y, b + r.gauss(0, 0.16), boshuzun * r.uniform(0.5, 1.2), -0.3 * math.cos(b), 0, 3), 1.7, xira(bosh, r.uniform(0.85, 1.1)), 0.4)


def shuvoq():
    """Kulrang-yashil shuvoq (Artemisia diffusa): past, mayin, dumaloq."""
    asos = novdalar(17, 300, 2.5, 0.35, 0, 0.05)
    ish = [p for q in asos for p in q[2:] for _ in range(5)]
    r.shuffle(ish)
    for q in asos:
        chiz(q, 4, rgb("6d6a50"), 0.5)
    for j, (x, y, a) in enumerate(ish):
        rang = ara(rgb("5e6648"), rgb("b4b796"), j / len(ish) * 0.8 + r.uniform(-0.1, 0.28))
        chiz(yur(x, y, a + r.uniform(-0.9, 0.9), r.uniform(16, 44), 0, 0.12, 4), 3.4, rang, 0.6)


def lola():
    """Bahorgi maysa ichida lolaqizg'aldoq."""
    ot(120, 220, 0.36, rgb("4d6a28"), rgb("a4b45c"), 4.2, 70)
    for _ in range(11):
        a = U + r.gauss(0, 0.16)
        q = yur(r.gauss(0, 100), 0, a, r.uniform(190, 360), 0, 0.03, 8)
        chiz(q, 2.6, rgb("6f8440"), 0.8)
        x, y = q[-1][:2]
        g = r.uniform(17, 26)
        qizil = ara(rgb("c4241a"), rgb("ea4a2a"), r.random())
        for k in range(4):
            b = k * 1.57 + r.uniform(-0.25, 0.25)
            c.set_source_rgb(*xira(qizil, r.uniform(0.82, 1.08)))
            c.save()
            c.translate(x + math.cos(b) * g * 0.42, y + math.sin(b) * g * 0.30)
            c.scale(g * 0.66, g * 0.52)
            c.arc(0, 0, 1, 0, 7)
            c.restore()
            c.fill()
        c.set_source_rgb(*rgb("2a1a16"))
        c.arc(x, y, g * 0.2, 0, 7)
        c.fill()


def shora():
    """Sho'r yerdagi etli, qizg'ish o't (Salicornia, Suaeda)."""
    for q in novdalar(24, 240, 2.6, 0.5, 0, 0.05):
        for k in range(1, len(q)):
            for s in (-1, 1):
                chiz(yur(q[k][0], q[k][1], q[k][2] + s * 0.55, r.uniform(22, 60), 0.3 * s, 0.04, 3), 5.5,
                     ara(ara(rgb("6f7a3a"), rgb("a8a05a"), r.random()), rgb("a8503e"), min(k / 14 + r.uniform(-0.2, 0.3), 0.85)), 0.7)


def postloq(i, past, tepa, urug, qat, oq=0.0):
    """Tik yoriqli po'stloq, chetlari ulanadi (faqat yon tomonga)."""
    y, x = np.mgrid[0:K, 0:K] / K
    g = np.random.default_rng(urug)
    h = np.zeros((K, K))
    for o in range(1, 7):
        for _ in range(5):
            kx, ky = g.integers(1, 3) * o * qat // 3 + 1, g.uniform(0.3, 1.2) * o
            h += np.sin(2 * np.pi * (kx * x + ky * y + 0.10 * np.sin(2 * np.pi * (x + 2 * y) + o) + g.random())) / o
    h = (h - h.min()) / (h.max() - h.min())
    h = np.clip((h - 0.2) * 1.6, 0, 1) * (0.9 + 0.1 * g.random((K, K)))
    q = np.array(past) * (1 - h[..., None]) + np.array(tepa) * h[..., None]
    if oq:
        dog = np.sin(2 * np.pi * (3 * x + 5 * y)) * np.sin(2 * np.pi * (2 * x - 7 * y) + 1) * np.sin(2 * np.pi * (5 * x + 11 * y))
        q = q * (1 - 0.5 * np.clip((dog - 0.35) * 5, 0, 1)[..., None] * oq)
    return i, q


katak(0, saksovul, rgb("4a5030"), rgb("adb07a"), 24, 0.9, 1.0)
katak(1, saksovul, rgb("2f3a1e"), rgb("7c8a4a"), 34, 1.7, 0.9)
katak(2, juzgun)
katak(3, yulgun)
katak(4, yantoq)
katak(5, isiriq)
katak(6, qamish)
katak(7, tol)
katak(8, shoxbarg, 5, 0.95, 410, rgb("3f5a22"), rgb("a3b955"), 31, 24)
katak(9, shoxbarg, 5, 1.35, 360, rgb("33521c"), rgb("9bb24e"), 40, 29, "6a5640", 0.3, 1, 1.0, 0.35)
katak(10, shoxbarg, 6, 1.5, 375, rgb("66704f"), rgb("c2c8a4"), 34, 10, "6b4a3a", 0.5, 2, 1.0, 0.45)
katak(11, shoxbarg, 6, 1.45, 375, rgb("566a3a"), rgb("b2ba80"), 27, 21, "8a775c", 0.2, 1)
katak(12, ot, 150, 430, 0.24, rgb("7d7238"), rgb("d8c888"), 3.6, 20, 0.7, rgb("ecdfb4"), 52, 0.5)
katak(13, shuvoq)
katak(14, ot, 210, 400, 0.30, rgb("3d5a20"), rgb("a2b554"), 5.5, 66, 0.8, rgb("b9b27a"), 34, 0.16)
katak(15, lola)
katak(18, shora)
katak(19, ot, 150, 270, 0.55, rgb("8a7440"), rgb("dcc890"), 3.8, 44, 0.8)
yuza.flush()
bgra = np.ndarray((K * QATOR, K * USTUN, 4), "u1", yuza.get_data()).astype(float)
al = bgra[..., 3:4]
q = np.where(al > 0, bgra[..., 2::-1] / np.maximum(al, 1) * 255, 0)
q = np.dstack([q, al])
for i, p in (postloq(16, rgb("6d5d4c"), rgb("a99a82"), 1, 24), postloq(17, rgb("94907e"), rgb("c6c3b0"), 2, 15, 0.8)):
    oy, ox = i // USTUN * K, i % USTUN * K
    q[oy:oy + K, ox:ox + K, :3] = p * 255
    q[oy:oy + K, ox:ox + K, 3] = 255
Image.fromarray(np.clip(q, 0, 255).astype("u1")).save(CHIQ, optimize=True)
print("barg.png", os.path.getsize(CHIQ) // 1024, "KB")
