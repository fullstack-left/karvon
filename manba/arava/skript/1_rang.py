"""Arava teksturasi: ../arava.png (1024). Bitta material: yog'och, mato, qop, sandiq, gilam, xomut."""
import os, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; S = 3; N = 1024
WOOD, DWOOD, LWOOD, BRN, IRON = (138, 104, 72), (92, 66, 46), (164, 130, 92), (56, 40, 30), (70, 64, 60)
CREAM, RED, DRED, IND, OCH, LEA, FELT, CANV, ROPE, CLOTH = (216, 196, 158), (148, 44, 36), (98, 28, 28), (38, 58, 92), (200, 146, 66), (92, 58, 40), (112, 92, 76), (180, 152, 112), (170, 138, 94), (206, 188, 154)
im = Image.new('RGB', (N * S, N * S), BRN); d = ImageDraw.Draw(im); R = lambda x0, y0, x1, y1, c: d.rectangle([x0 * S, y0 * S, x1 * S - 1, y1 * S - 1], fill=c)
def dia(cx, cy, a, b, c): d.polygon([(cx * S, (cy - b) * S), ((cx + a) * S, cy * S), (cx * S, (cy + b) * S), ((cx - a) * S, cy * S)], fill=c)
def disc(cx, cy, r, c): d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=c)
def line(p, w, c): d.line([(x * S, y * S) for x, y in p], fill=c, width=int(w * S), joint='curve')
rng = np.random.default_rng(3); tint = lambda c, k: tuple(int(np.clip(v * k, 0, 255)) for v in c)
# tub taxtalari 0..512 x 0..300, yog'och xoda 512..1024 x 0..150, o'ymakor taxta 512..1024 x 150..300
for i in range(6): y = i * 50; R(0, y, 512, y + 50, tint(WOOD, rng.uniform(.86, 1.12))); R(0, y + 47, 512, y + 50, BRN); [disc(x, y + 24, 3, IRON) for x in (14, 250, 498)]
R(512, 0, 1024, 150, WOOD); R(512, 150, 1024, 300, LWOOD); R(512, 150, 1024, 162, DWOOD); R(512, 288, 1024, 300, DWOOD); R(512, 168, 1024, 173, RED); R(512, 277, 1024, 282, RED)
for i in range(8):
    x = 544 + i * 64; disc(x, 225, 27, DWOOD); disc(x, 225, 22, LWOOD)
    for k in range(6): a = k * np.pi / 3; disc(x + 12 * np.cos(a), 225 + 12 * np.sin(a), 6, DWOOD)
    disc(x, 225, 5, RED); dia(x + 32, 225, 6, 30, DWOOD)
# g'ildirak: to'g'in yoni 300..350 (bo'g'inlar), tishi 350..394 (mixlar), kegay va gupchak 394..440
R(0, 300, 1024, 350, WOOD); R(0, 300, 1024, 305, DWOOD); R(0, 345, 1024, 350, DWOOD)
for i in range(8): x = i * 128; R(x, 300, x + 4, 350, BRN); [disc(x + q, 325, 4, IRON) for q in (20, 112)]
R(0, 350, 1024, 394, DWOOD); [(disc(i * 32 + 16, 361, 6, IRON), disc(i * 32 + 32, 383, 6, IRON)) for i in range(32)]
R(0, 394, 256, 440, LWOOD); R(256, 394, 512, 440, DWOOD); R(256, 402, 512, 407, IRON); R(256, 427, 512, 432, IRON); R(512, 394, 1024, 440, LEA); R(512, 398, 1024, 402, OCH); R(512, 432, 1024, 436, OCH)
# soyabon matosi 0..512 x 440..640 (x old-orqa, y yoy bo'ylab), panjara 512..768, xomut namati 768..1024
R(0, 440, 512, 640, CLOTH)
for y in range(446, 640, 25): R(0, y, 512, y + 7, (150, 96, 70)); R(0, y + 10, 512, y + 12, IND)
for x in (0, 500): R(x, 440, x + 12, 640, DRED)
R(512, 440, 768, 640, BRN); [R(512 + i * 36, 440, 526 + i * 36, 640, WOOD) for i in range(8)]; R(512, 440, 768, 462, WOOD); R(512, 530, 768, 548, WOOD)
R(768, 440, 1024, 640, FELT); [line([(768 + i * 16, 448), (776 + i * 16, 448)], 3, CREAM) for i in range(16)]; [line([(768 + i * 16, 632), (776 + i * 16, 632)], 3, CREAM) for i in range(16)]; [dia(784 + i * 32, 540, 11, 26, DRED) for i in range(8)]
# qop 0..320 x 640..1024, sandiq oldi 320..640 x 640..840, qopqog'i 840..1024
R(0, 640, 320, 1024, CANV); [R(x, 640, x + 9, 1024, (120, 86, 62)) for x in (56, 76, 216, 236)]; [line([(158, 646 + k * 12), (164, 652 + k * 12)], 3, BRN) for k in range(32)]
for y0, y1 in ((640, 840), (840, 1024)):
    R(320, y0, 640, y1, (120, 46, 34)); R(320, y0, 640, y0 + 12, IRON); R(320, y1 - 12, 640, y1, IRON)
    for x in (320, 392, 556, 628): R(x, y0, x + 12, y1, IRON); [disc(x + 6, y0 + 16 + k * 24, 2.6, OCH) for k in range(int((y1 - y0) / 24))]
    dia(480, (y0 + y1) / 2, 62, 66, OCH); dia(480, (y0 + y1) / 2, 53, 57, (30, 84, 84)); dia(480, (y0 + y1) / 2, 26, 28, OCH); dia(480, (y0 + y1) / 2, 18, 20, RED)
R(468, 640, 492, 676, IRON); disc(480, 664, 4, BRN)
# gilam 640..1024 x 640..860 (x atrofida, y bo'yi), ko'ndalang kesimi 640..768 x 860..1024, arqon 768..832, ko'rpacha 832..1024
R(640, 640, 1024, 860, RED)
for a, b, c in ((640, 648, CREAM), (648, 666, IND), (666, 671, CREAM), (829, 834, CREAM), (834, 852, IND), (852, 860, CREAM)): R(640, a, 1024, b, c)
for i in range(6): x = 672 + i * 64; dia(x, 750, 28, 62, OCH); dia(x, 750, 23, 54, DRED); dia(x, 750, 13, 32, CREAM); dia(x, 750, 7, 18, IND)
for i in range(16): dia(652 + i * 24, 657, 7, 7, OCH); dia(652 + i * 24, 843, 7, 7, OCH)
R(640, 860, 768, 1024, DRED); t = np.linspace(0, 1, 160); line([(704 + 60 * q * np.cos(q * 26), 942 + 60 * q * np.sin(q * 26)) for q in t], 5, CREAM)
R(768, 860, 832, 1024, ROPE); x = 832; k = 0
while x < 1024: c, w = [(IND, 26), (CREAM, 5), (RED, 20), (OCH, 8)][k % 4]; R(x, 860, min(x + w, 1024), 1024, c); x += w; k += 1
a = (np.asarray(im, np.float32).reshape(N, S, N, S, 3).mean((1, 3)) / 255) ** 2.2; Y, X = np.mgrid[0:N, 0:N].astype(np.float32); m = np.ones((N, N), np.float32); q_ = lambda x0, y0, x1, y1: (slice(y0, y1), slice(x0, x1))
def nz(fx, fy, s): n = gaussian_filter(np.random.default_rng(s).standard_normal((N, N)).astype(np.float32), (fy, fx), mode='wrap'); return n / n.std()
gr = nz(46, 1.3, 1) * .12 + nz(70, 5, 2) * .10 + nz(9, 9, 3) * .04
for q in (q_(0, 0, 1024, 300), q_(0, 300, 1024, 440), q_(512, 440, 768, 640)): m[q] = (1 + gr)[q]
q = q_(0, 394, 256, 440); m[q] *= (1 + .10 * nz(1.2, 20, 4))[q]
q = q_(0, 440, 512, 640); m[q] = ((1 + .05 * np.sin(X * 2) * np.sin(Y * 2) + .07 * nz(5, 18, 5) + .06 * nz(20, 20, 6)) * (.74 + .34 * np.sin((Y - 440) / 200 * np.pi)))[q]
q = q_(768, 440, 1024, 640); m[q] = ((1 + .08 * nz(1.5, 1.5, 7) + .07 * nz(8, 8, 8)) * (.70 + .42 * np.sin((Y - 440) / 200 * np.pi)))[q]
an = X / 320 * 2 * np.pi; q = q_(0, 640, 320, 1024); m[q] = ((.80 + .26 * np.cos(an)) * (1 + .10 * np.sin(X * 2.1) * np.sin(Y * 2.1) + .10 * nz(12, 12, 9) + .10 * nz(3, 20, 10)) * (1 - .35 * np.exp(-((np.abs(Y - 832) - 192) / 24) ** 2)))[q]
q = q_(320, 640, 640, 1024); m[q] = ((1 + gr * .7) * (1.08 - .25 * ((Y - 640) % 200) / 200))[q]
an = (X - 640) / 384 * 2 * np.pi; q = q_(640, 640, 1024, 860); m[q] = ((.84 + .24 * np.cos(an)) * (1 + .08 * np.sin(Y * 2.2) + .07 * nz(8, 8, 11)))[q]
q = q_(640, 860, 768, 1024); m[q] = (.9 + .08 * nz(3, 3, 12))[q]; q = q_(768, 860, 832, 1024); m[q] = (.72 + .42 * np.abs(np.sin((X * .6 + Y) * np.pi / 14)))[q]
q = q_(832, 860, 1024, 1024); m[q] = (.80 + .28 * np.abs(np.sin((Y - 860) * np.pi / 41)) ** .5 + .05 * nz(1, 3, 13))[q]
a = np.clip(a * m[..., None], 0, 1) ** (1 / 2.2); Image.fromarray((a * 255 + .5).astype(np.uint8)).save(OUT + 'arava.png', optimize=True)
