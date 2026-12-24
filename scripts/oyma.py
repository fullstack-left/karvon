"""1.5 dagi devor o'ymalari: 8 ta rasm bitta varaqda (4x2), toshga urib o'yilgan uslubda.

  python3 scripts/oyma.py      (numpy, pillow, scipy)
0 tuya, yulduz boshi ustida (otaning muhri)   1 tuya, yulduzsiz   2 tuya, yulduz orqasida (soxta muhr)
3 tog' echkisi   4 quyosh   5 otliq   6 qo'l izi   7 daraxt
"""
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

ILDIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
K, N = 4, 256  # chizishda kattalashtirish, katak
S = N * K


def tuya():
    """Bosh menyudagi yulduzli tuyaning o'zi: osmondan tekislikka tushiriladi."""
    p = np.array(json.load(open(os.path.join(ILDIZ, "game/data/stars.json")))["camel"])[:, :3]
    o = p.mean(0) / np.linalg.norm(p.mean(0))
    # menyudagi kabi: tepa tomoni yulduz osmonida qayerda bo'lsa, burib to'g'rilaymiz
    a = np.cross(o, [0, 0, 1.0])
    a /= np.linalg.norm(a)
    b = np.cross(a, o)
    q = np.c_[p @ a, p @ b]
    return q - (q.min(0) + q.max(0)) / 2


def chiz(d, nuq, eni, yop=False):
    nuq = [(x * S, y * S) for x, y in nuq]
    d.line(nuq + ([nuq[0]] if yop else []), fill=255, width=int(eni * S), joint="curve")
    for x, y in nuq:
        r = eni * S / 2
        d.ellipse((x - r, y - r, x + r, y + r), fill=255)


def yulduz(d, x, y, r):
    pts = []
    for i in range(16):
        q = (1.0, 0.26, 0.5, 0.26)[i % 4] * r
        pts.append(((x + q * math.sin(math.pi * i / 8)) * S, (y - q * math.cos(math.pi * i / 8)) * S))
    d.polygon(pts, fill=255)


def tana(d, burchak=math.pi + 0.50, x=0.48, y=0.60, big=0.72):
    q = TUYA @ np.array([[math.cos(burchak), -math.sin(burchak)], [math.sin(burchak), math.cos(burchak)]])
    q = q / np.ptp(q[:, 0]) * big
    pts = [(x + a, y - b) for a, b in q]
    for a, b in zip(pts, pts[1:]):
        if math.dist(a, b) < 0.05:
            chiz(d, [a, b], 0.020)
    return pts


def rasm(i):
    m = Image.new("L", (S, S))
    d = ImageDraw.Draw(m)
    if i < 3:
        pts = tana(d)
        x1 = max(p[0] for p in pts)
        yt = min(p[1] for p in pts)
        if i == 0:
            yulduz(d, x1 - 0.07, yt - 0.10, 0.095)
        if i == 2:
            yulduz(d, min(p[0] for p in pts) - 0.03, yt + 0.05, 0.095)
    elif i == 3:
        chiz(d, [(.26, .52), (.40, .50), (.56, .50), (.66, .46)], .075)
        for x in (.28, .36, .56, .63):
            chiz(d, [(x, .54), (x - .01, .66), (x + .01, .78)], .022)
        chiz(d, [(.66, .46), (.72, .37), (.80, .40)], .045)
        for k in (0, .05):
            t = np.linspace(0, 1, 14)
            chiz(d, [(.73 - .30 * a - k * .4, .35 - .20 * math.sin(a * 2.6) + k + .05 * a) for a in t], .018)
        chiz(d, [(.26, .52), (.22, .48)], .02)
    elif i == 4:
        chiz(d, [(.5 + .15 * math.cos(a), .5 + .15 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)], .024)
        d.ellipse((.46 * S, .46 * S, .54 * S, .54 * S), fill=255)
        for a in np.linspace(0, 2 * math.pi, 13)[:-1]:
            chiz(d, [(.5 + .20 * math.cos(a), .5 + .20 * math.sin(a)), (.5 + .33 * math.cos(a + .06), .5 + .33 * math.sin(a + .06))], .022)
    elif i == 5:
        chiz(d, [(.24, .58), (.40, .57), (.58, .56)], .075)
        chiz(d, [(.58, .56), (.68, .44), (.78, .47)], .045)
        chiz(d, [(.24, .58), (.17, .66)], .02)
        for a in ([(.27, .60), (.22, .70), (.27, .81)], [(.34, .60), (.36, .71), (.32, .81)], [(.54, .60), (.52, .71), (.58, .80)], [(.60, .58), (.68, .66), (.66, .77)]):
            chiz(d, a, .022)
        chiz(d, [(.42, .54), (.43, .36)], .045)
        d.ellipse((.39 * S, .22 * S, .48 * S, .31 * S), fill=255)
        chiz(d, [(.43, .40), (.55, .38)], .02)
        chiz(d, [(.52, .24), (.57, .54)], .012)
    elif i == 6:
        chiz(d, [(.50, .62), (.50, .70)], .20)
        for a, L in ((-.62, .20), (-.26, .29), (.02, .31), (.29, .28)):
            chiz(d, [(.50 + .09 * math.sin(a) * 1.6, .58 - .04), (.50 + (.12 + L) * math.sin(a), .58 - (.10 + L) * math.cos(a))], .050)
        chiz(d, [(.58, .68), (.70, .60), (.75, .52)], .048)
    else:
        chiz(d, [(.50, .84), (.50, .24)], .032)
        for k, y in enumerate((.70, .58, .46, .35)):
            L = .24 - .045 * k
            for s in (-1, 1):
                chiz(d, [(.50, y), (.50 + s * L * .6, y - .05), (.50 + s * L, y - .14)], .022)
    return np.asarray(m, float) / 255


TUYA = tuya()
varaq = np.zeros((2 * N, 4 * N, 4))
rng = np.random.default_rng(4)
for i in range(8):
    m = rasm(i)
    # toshga urilgan: chekkasi notekis, ichi nuqta-nuqta
    g = nd.gaussian_filter(rng.normal(size=(S, S)), 5) * 5 * math.sqrt(math.pi) * 2
    e = nd.gaussian_filter(m, 4) + 0.10 * g
    kes = np.clip((e - 0.42) / 0.16, 0, 1)
    dona = nd.gaussian_filter(rng.normal(size=(S, S)), 3)
    dona = (dona - dona.min()) / np.ptp(dona)
    chuq = nd.gaussian_filter(kes, 6)
    gy, gx = np.gradient(chuq)
    yor = np.clip((gx + gy) * 22, -1, 1)  # pastki o'ng cheti yorug'
    c = np.array([0.20, 0.13, 0.085])[None, None] * (0.75 + 0.6 * dona[..., None]) + np.clip(yor, 0, 1)[..., None] * np.array([0.72, 0.56, 0.38])
    chet = np.clip(nd.gaussian_filter(m, 11) * 1.5, 0, 1) * 0.28
    al = np.clip(kes * (0.72 + 0.28 * dona) + np.clip(yor, 0, 1) * 0.55 + chet * (1 - kes), 0, 1)
    q = np.dstack([np.clip(c, 0, 1), al]).reshape(N, K, N, K, 4).mean((1, 3))
    y, x = divmod(i, 4)
    varaq[y * N:(y + 1) * N, x * N:(x + 1) * N] = q
chiq = os.path.join(ILDIZ, "game/assets/bino/oyma.png")
Image.fromarray((varaq * 255 + 0.5).astype("uint8"), "RGBA").save(chiq)
print("oyma.png", os.path.getsize(chiq) // 1024, "KB")
fon = Image.new("RGBA", (4 * N, 2 * N), (190, 150, 105, 255))
fon.alpha_composite(Image.open(chiq))
fon.convert("RGB").save("/tmp/oyma_korish.png")
