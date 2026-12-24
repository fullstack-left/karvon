"""Eshak anjomi teksturasi: ../eshak_anjom.png (1024). Uslubi ot anjominiki bilan bir xil."""
import os, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; S = 3; N = 1024
FELT, DFELT, CREAM, RED, DRED, IND, OCH, BRN = (122, 98, 74), (84, 64, 50), (212, 190, 152), (150, 48, 38), (104, 32, 30), (40, 58, 88), (196, 142, 66), (64, 44, 34)
CANV, ROPE, LEA, STRAW, GOUR = (178, 150, 110), (172, 140, 94), (100, 66, 44), (196, 164, 92), (178, 112, 52)
im = Image.new('RGB', (N * S, N * S), BRN); d = ImageDraw.Draw(im); R = lambda x0, y0, x1, y1, c: d.rectangle([x0 * S, y0 * S, x1 * S - 1, y1 * S - 1], fill=c)
def dia(cx, cy, a, b, c): d.polygon([(cx * S, (cy - b) * S), ((cx + a) * S, cy * S), (cx * S, (cy + b) * S), ((cx - a) * S, cy * S)], fill=c)
def line(p, w, c): d.line([(x * S, y * S) for x, y in p], fill=c, width=int(w * S))
# A: to'qim 0..1024 x 0..300 (x ustidan aylanib, y old-orqa): namat, chetida tikish, yamoqlar
R(0, 0, 1024, 300, FELT); R(0, 0, 1024, 26, DFELT); R(0, 274, 1024, 300, DFELT); R(0, 0, 34, 300, DFELT); R(990, 0, 1024, 300, DFELT)
for i in range(64): line([(10 + i * 16, 32), (18 + i * 16, 32)], 3, CREAM); line([(10 + i * 16, 268), (18 + i * 16, 268)], 3, CREAM)
for x in (60, 964): R(x - 6, 40, x + 6, 260, RED); [dia(x, 56 + i * 21, 6, 8, CREAM) for i in range(10)]
for x, y, w, h, c in ((170, 90, 92, 84, (92, 82, 78)), (800, 150, 78, 72, (140, 92, 62))):
    R(x, y, x + w, y + h, c); [line([(x + 4 + k * 12, y - 3), (x + 4 + k * 12, y + 5)], 2.5, CREAM) for k in range(w // 12)]; [line([(x + 4 + k * 12, y + h - 5), (x + 4 + k * 12, y + h + 3)], 2.5, CREAM) for k in range(w // 12)]
# B: qop 0..512 x 300..620 (x atrofida, y bo'yi)
R(0, 300, 512, 620, CANV); [R(x, 300, x + 13, 620, (118, 84, 62)) for x in (92, 124, 348, 380)]; [line([(256, 306 + k * 12), (262, 312 + k * 12)], 3, BRN) for k in range(26)]
# C: xurjun 512..1024 x 300..620: yo'l-yo'l gilam
y = 300; pat = [(RED, 30), (CREAM, 5), (IND, 24), (CREAM, 5), (OCH, 12), (DRED, 40), (OCH, 12), (CREAM, 5), (IND, 24), (CREAM, 5)]; k = 0
while y < 620:
    c, w = pat[k % len(pat)]; R(512, y, 1024, min(y + w, 620), c)
    if w == 40: [(dia(532 + i * 40, y + 20, 17, 17, CREAM), dia(532 + i * 40, y + 20, 10, 10, IND)) for i in range(13)]
    if w == 24: [dia(524 + i * 24, y + 12, 7, 9, OCH) for i in range(22)]
    y += w; k += 1
# D arqon, E to'rva to'ri, F charm, G popuk, H qovoq
R(0, 620, 128, 1024, ROPE); R(128, 620, 512, 1024, STRAW)
for i in range(-14, 22): line([(128 + i * 34, 620), (128 + i * 34 + 260, 1024)], 4, BRN); line([(128 + i * 34, 1024), (128 + i * 34 + 260, 620)], 4, BRN)
R(496, 620, 1024, 690, LEA); R(512, 626, 1024, 632, CREAM); R(512, 678, 1024, 684, CREAM); R(512, 690, 640, 1024, DRED); R(640, 690, 1024, 1024, GOUR)
a = (np.asarray(im, np.float32).reshape(N, S, N, S, 3).mean((1, 3)) / 255) ** 2.2; Y, X = np.mgrid[0:N, 0:N].astype(np.float32); m = np.ones((N, N), np.float32); q_ = lambda x0, y0, x1, y1: (slice(y0, y1), slice(x0, x1))
def nz(fx, fy, s): n = gaussian_filter(np.random.default_rng(s).standard_normal((N, N)).astype(np.float32), (fy, fx), mode='wrap'); return n / n.std()
q = q_(0, 0, 1024, 300); m[q] = ((1 + .08 * nz(1.5, 1.5, 1) + .08 * nz(12, 12, 2) + .06 * nz(2, 7, 3)) * (1.12 - .40 * np.clip(np.abs(X - 512) / 512, 0, 1) ** 2.2))[q]
an = X / 512 * 2 * np.pi; lit = .80 + .26 * np.cos(an)                                             # qop: tepasi yorug', osti qorong'i
q = q_(0, 300, 512, 620); m[q] = (lit * (1 + .10 * np.sin(X * 2.1) * np.sin(Y * 2.1) + .08 * nz(1, 3, 4) + .10 * nz(14, 14, 5) + .10 * nz(3, 22, 6)) * (1 - .35 * np.exp(-((np.abs(Y - 460) - 160) / 22) ** 2)))[q]
q = q_(512, 300, 1024, 620); m[q] = ((1 + .10 * np.sin(X * 1.5) * (np.sin(Y * 2.4) > 0) + .06 * nz(4, 1, 7) + .08 * nz(16, 16, 8)) * (1.10 - .34 * (np.abs(Y - 460) / 160) ** 3))[q]
q = q_(0, 620, 128, 1024); m[q] = (.70 + .42 * np.abs(np.sin((X * .6 + Y) * np.pi / 15)) + .06 * nz(1, 1, 9))[q]
q = q_(128, 620, 512, 1024); m[q] = ((1 + .22 * np.tanh(nz(2, 9, 10)) + .16 * np.tanh(nz(9, 2, 11))) * (1.12 - .5 * (Y - 620) / 404))[q]
q = q_(496, 620, 1024, 690); m[q] = (1 + .08 * nz(6, 2, 12))[q]; q = q_(512, 690, 640, 1024); m[q] = ((1.2 - .6 * (Y - 690) / 334) * (1 + .22 * np.tanh(nz(1.3, 30, 13))))[q]
q = q_(640, 690, 1024, 1024); m[q] = ((1.15 - .5 * (Y - 690) / 334) * (1 + .10 * nz(10, 14, 14)))[q]
a = np.clip(a * m[..., None], 0, 1) ** (1 / 2.2); Image.fromarray((a * 255 + .5).astype(np.uint8)).save(OUT + 'eshak_anjom.png', optimize=True)
