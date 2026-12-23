"""Yuk teksturasi (1024): namat naqshi, bekasam matosi, yog'och, charm, tasma, jez, arqon, popuk. Hammasi shu yerda chiziladi."""
import os, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, zoom
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; S = 3; N = 1024
rng = np.random.default_rng(5); im = Image.new('RGB', (N * S, N * S), (120, 90, 60)); d = ImageDraw.Draw(im)
RED, DRED, CREAM, IND, OCH, BRN = (150, 42, 32), (108, 28, 24), (228, 206, 164), (38, 54, 92), (204, 142, 58), (74, 46, 30)
R = lambda x0, y0, x1, y1, c: d.rectangle([x0 * S, y0 * S, x1 * S - 1, y1 * S - 1], fill=c)
def pline(pts, w, c):
    p = [(x * S, y * S) for x, y in pts]; d.line(p, fill=c, width=int(w * S), joint='curve'); r = w * S / 2
    for x, y in (p[0], p[-1]): d.ellipse([x - r, y - r, x + r, y + r], fill=c)
def horn(cx, cy, k, up, w, c):
    """qo'chqor shoxi: o'q va ikki tomonga buralgan jingalak"""
    for g in (-1, 1):
        t = np.linspace(0, 1, 40); a = np.pi * (1.0 - 2.35 * t); r = k * .42 * (1 - .72 * t)
        pline([(cx + g * (k * .46 + r_ * np.cos(a_)) , cy - up * (k * .55 + r_ * np.sin(a_))) for r_, a_ in zip(r, a)], w, c)
    pline([(cx, cy + up * k * .35), (cx, cy - up * k * .62)], w, c)
def diamond(cx, cy, a, b, c): d.polygon([(cx * S, (cy - b) * S), ((cx + a) * S, cy * S), (cx * S, (cy + b) * S), ((cx - a) * S, cy * S)], fill=c)
def zig(x0, x1, y, h, step, c):
    n = int(round((x1 - x0) / step)); st = (x1 - x0) / n
    for i in range(n): d.polygon([((x0 + i * st) * S, (y + h) * S), ((x0 + (i + .5) * st) * S, y * S), ((x0 + (i + 1) * st) * S, (y + h) * S)], fill=c)
# A: namat 0..1024 x 0..400
R(0, 0, 1024, 400, RED)
for a, b, c in ((0, 14, BRN), (14, 24, CREAM), (24, 50, IND), (50, 58, OCH)):
    R(0, a, 1024, b, c); R(0, 400 - b, 1024, 400 - a, c); R(a, a, b, 400 - a, c); R(1024 - b, a, 1024 - a, 400 - a, c)
zig(26, 998, 28, 18, 27, CREAM); zig(26, 998, 354, 18, 27, CREAM)
for i in range(13): diamond(37, 72 + i * 21.4, 7, 8, CREAM); diamond(987, 72 + i * 21.4, 7, 8, CREAM)
for i in range(6):
    cx = 58 + (i + .5) * 908 / 6
    diamond(cx, 200, 70, 122, DRED); diamond(cx, 200, 58, 102, OCH); diamond(cx, 200, 51, 90, IND)
    horn(cx, 186, 46, 1, 7, CREAM); horn(cx, 214, 46, -1, 7, CREAM); diamond(cx, 200, 11, 13, RED)
for i in range(7):
    cx = 58 + i * 908 / 6; cx = min(max(cx, 82), 942)
    horn(cx, 100, 40, -1, 6, OCH); horn(cx, 300, 40, 1, 6, OCH); diamond(cx, 200, 9, 22, CREAM)
# B: bekasam 0..640 x 400..760 (yo'llar tik)
x = 0; k = 0; pat = [(IND, 26), (CREAM, 6), (RED, 22), (OCH, 7), (IND, 5), (CREAM, 20), (IND, 5), (OCH, 7), (RED, 22), (CREAM, 6), (IND, 26), (OCH, 8)]
while x < 640: c, w = pat[k % len(pat)]; R(x, 400, min(x + w, 640), 760, c); x += w; k += 1
# C yog'och, D charm, E tasma, F jez, G arqon, H popuk, I ko'rpacha
R(640, 400, 832, 760, (128, 84, 48)); R(832, 400, 1024, 760, (112, 70, 42)); R(0, 760, 1024, 824, DRED); R(0, 760, 1024, 768, OCH); R(0, 816, 1024, 824, OCH)
for i in range(32): diamond(16 + i * 32, 792, 13, 17, CREAM if i % 2 else IND); diamond(16 + i * 32, 792, 6, 8, RED)
R(0, 824, 256, 1024, (186, 138, 62)); R(256, 824, 512, 1024, (176, 142, 96)); R(512, 824, 768, 1024, RED); R(768, 824, 1024, 1024, DRED)
R(776, 832, 1016, 1016, OCH); R(784, 840, 1008, 1008, IND); R(792, 848, 1000, 1000, RED); horn(896, 908, 58, 1, 8, CREAM); horn(896, 940, 58, -1, 8, CREAM); diamond(896, 924, 12, 14, OCH)
for a, b in ((812, 868), (980, 868), (812, 980), (980, 980)): diamond(a, b, 12, 12, CREAM)
a = np.asarray(im, np.float32).reshape(N, S, N, S, 3).mean((1, 3)) / 255; a = a ** 2.2
Y, X = np.mgrid[0:N, 0:N].astype(np.float32)
def nz(fx, fy, s): n = np.random.default_rng(s).standard_normal((N, N)).astype(np.float32); n = gaussian_filter(n, (fy, fx), mode='wrap'); return n / n.std()
m = np.ones((N, N), np.float32); reg = lambda x0, y0, x1, y1: (slice(y0, y1), slice(x0, x1))
A = reg(0, 0, 1024, 400); m[A] = (1 + .07 * nz(1.2, 1.2, 1) + .06 * nz(9, 9, 2) + .05 * nz(1, 5, 3))[A]                   # namat: tolali
q = reg(0, 400, 640, 760); weave = 1 + .06 * np.sin(Y * 2.1) + .05 * nz(1, 3, 4) + .06 * nz(20, 20, 5); fold = nz(14, 60, 6); m[q] = (weave * (1 + .10 * np.tanh(fold)))[q]
v = (Y - 400) / 360; m[q] *= (1.10 - .50 * np.clip(v, 0, 1) ** 2.2)[q]                                                  # sumka pasti soyada
q = reg(640, 400, 832, 760); gr = nz(1.6, 40, 7) * .11 + nz(5, 60, 8) * .10; m[q] = (1 + gr)[q]
q = reg(832, 400, 1024, 760); m[q] = (1 + .10 * nz(10, 14, 9) + .05 * nz(1.5, 1.5, 10) + .04 * nz(3, 12, 11))[q] * (1.12 - .45 * np.clip(v, 0, 1) ** 1.6)[q]
q = reg(0, 760, 1024, 824); m[q] = (1 + .06 * np.sin(X * 1.9) + .05 * nz(1.2, 1.2, 12))[q]
q = reg(0, 824, 256, 1024); w = (Y - 824) / 200; m[q] = ((.62 + .75 * np.exp(-((w - .30) / .13) ** 2) + .25 * np.exp(-((w - .78) / .05) ** 2)) * (1 + .05 * nz(6, 2, 13)))[q]
q = reg(256, 824, 512, 1024); m[q] = (.80 + .34 * np.abs(np.sin((X * .5 + Y) * np.pi / 16)) + .05 * nz(1, 1, 14))[q]
q = reg(512, 824, 768, 1024); m[q] = ((1.15 - .55 * w) * (1 + .20 * np.tanh(nz(1.3, 30, 15))))[q]
q = reg(768, 824, 1024, 1024); m[q] = (1 + .06 * nz(1.2, 1.2, 16) + .05 * nz(8, 8, 17))[q]
a = a * m[..., None]
# sumkaga bo'yalgan arqon (2 ta tik, 1 ta yotiq) va uning soyasi
rope = np.array([.44, .28, .13])
def band(mask_d, half, tw):
    global a
    sh = np.exp(-(np.maximum(np.abs(mask_d) - half, 0) / 5) ** 2) * .55; a = a * (1 - sh[..., None]); k = np.clip(half + .5 - np.abs(mask_d), 0, 1)[..., None]
    c = rope * ((.72 + .5 * np.abs(np.sin(tw * np.pi / 9))) * (1.15 - .5 * (mask_d / half) ** 2))[..., None]; a = a * (1 - k) + c * k
B = (Y >= 400) & (Y < 760) & (X < 640); a0 = a.copy(); 
for x0 in (112, 208, 432, 528): band(np.where(B, X - x0, 999), 6.5, Y + X)
band(np.where(B, Y - 560, 999), 6.5, X + Y); a = np.where(B[..., None], a, a0)
a = np.clip(a, 0, 1) ** (1 / 2.2); Image.fromarray((a * 255 + .5).astype(np.uint8)).save(OUT + 'yuk.png', optimize=True)
