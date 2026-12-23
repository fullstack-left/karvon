"""Cho'l o'simliklarining rasmini chizadi: game/assets/osimlik.png (saksovul, yantoq, chalov, qamish).

  python3 scripts/osimlik.py      (cairocffi kerak)
"""
import math
import os
import random

import cairocffi as cairo

ENI, BOYI = 256, 256
CHIQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game", "assets", "osimlik.png")
yuza = cairo.ImageSurface(cairo.FORMAT_ARGB32, ENI * 4, BOYI)
c = cairo.Context(yuza)
c.set_line_cap(cairo.LINE_CAP_ROUND)
r = random.Random(4)


def chiziq(x, y, x2, y2, qalin, rang, egri=0.0):
    c.set_source_rgb(*rang)
    c.set_line_width(qalin)
    c.move_to(x, y)
    mx, my = (x + x2) / 2 + egri * (y2 - y), (y + y2) / 2 - egri * (x2 - x)
    c.curve_to(mx, my, mx, my, x2, y2)
    c.stroke()


def aralash(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def saksovul(ox):
    """Bukri tana, ingichka osilgan kulrang-yashil novdalar."""
    c.save()
    c.rectangle(ox + 2, 0, 252, BOYI)
    c.clip()
    c.translate(ox + 128, 252)
    c.scale(0.86, 0.96)
    c.translate(-ox - 142, -252)
    novdalar = []

    def shox(x, y, burchak, uzun, qalin, daraja):
        for _ in range(3):
            x2, y2 = x + math.cos(burchak) * uzun / 3, y - math.sin(burchak) * uzun / 3
            yorug = 0.5 + 0.5 * math.cos(burchak)
            chiziq(x, y, x2, y2, qalin, aralash((0.25, 0.18, 0.13), (0.52, 0.42, 0.31), yorug), r.uniform(-0.2, 0.2))
            x, y = x2, y2
            burchak += r.uniform(-0.38, 0.38)
            qalin *= 0.86
        if daraja == 0 or uzun < 14:
            novdalar.append((x, y))
            return
        for _ in range(2 if daraja < 3 else 3):
            shox(x, y, burchak + r.uniform(-0.85, 0.85), uzun * r.uniform(0.60, 0.80), qalin * 0.72, daraja - 1)
        novdalar.append((x, y))

    for b in (1.95, 1.45, 1.1):
        shox(ox + 128, 252, b, 84, 11, 3)
    r.shuffle(novdalar)
    for x, y in novdalar:
        for _ in range(15):
            a = r.uniform(-0.5, math.pi + 0.5)
            u = r.uniform(12, 30)
            x2 = x + math.cos(a) * u
            y2 = max(y - math.sin(a) * u * 0.8 + r.uniform(0, 12), 6)
            t = min(max((250 - y2) / 230 + r.uniform(-0.25, 0.25), 0), 1)
            chiziq(x, y, x2, y2, r.uniform(1.6, 2.8), aralash((0.27, 0.29, 0.17), (0.60, 0.60, 0.38), t), 0.15)
    c.restore()


def yantoq(ox):
    """Past, dumaloq, tikanli tup."""
    for i in range(210):
        a = math.pi * r.uniform(0.04, 0.96)
        u = r.uniform(50, 118) * (0.72 + 0.28 * math.sin(a))
        x2, y2 = ox + 128 + math.cos(a) * u, 252 - math.sin(a) * u * 0.92
        t = i / 210 * 0.7 + r.uniform(0, 0.3)
        rang = aralash((0.28, 0.27, 0.13), (0.66, 0.60, 0.35), t)
        chiziq(ox + 128 + math.cos(a) * 10, 252, x2, y2, r.uniform(1.5, 2.6), rang, r.uniform(-0.12, 0.12))
        for k in (0.55, 0.75, 0.92):
            px, py = ox + 128 + (x2 - ox - 128) * k, 252 + (y2 - 252) * k
            b = a + r.choice((-0.8, 0.8))
            chiziq(px, py, px + math.cos(b) * 12, py - math.sin(b) * 12, 1.6, rang)


def ot(ox, soni, baland, yon, past, tepa, bosh=None):
    """Tik o'sadigan o't: chalov yoki qamish."""
    for i in range(soni):
        x = ox + 128 + r.gauss(0, 24)
        a = r.gauss(0, yon)
        h = baland * r.uniform(0.6, 1.0)
        x2 = min(max(x + math.sin(a) * h, ox + 5), ox + 250)
        t = i / soni * 0.6 + r.uniform(0, 0.4)
        chiziq(x, 252, x2, 252 - math.cos(a) * h, r.uniform(1.8, 3.6), aralash(past, tepa, t), r.uniform(-0.16, 0.16))
        if bosh and r.random() < 0.4:
            y2 = 252 - math.cos(a) * h
            chiziq(x2, y2, x2 + math.sin(a) * 20 + 5, max(y2 - 20, 4), 6.5, bosh)


saksovul(0)
yantoq(256)
ot(512, 130, 180, 0.42, (0.36, 0.36, 0.14), (0.76, 0.69, 0.40))
ot(768, 90, 226, 0.16, (0.24, 0.33, 0.13), (0.58, 0.62, 0.30), (0.58, 0.45, 0.31))
os.makedirs(os.path.dirname(CHIQ), exist_ok=True)
yuza.write_to_png(CHIQ)
print("osimlik.png", os.path.getsize(CHIQ) // 1024, "KB")
