"""Anjom teksturasi (1024): anjom.png (oddiy) va anjom_boy.png (boyroq), UV bir xil. Naqshlar tuya yukidagi uslubda, hammasi shu yerda chiziladi."""
import os, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; S = 3; N = 1024
SET = {   # asos, to'q, och, ikkinchi, sariq, qo'ng'ir, charm, yog'och, metall, popuk
 'anjom': dict(RED=(122, 62, 44), DRED=(84, 48, 38), CREAM=(206, 184, 146), IND=(62, 62, 72), OCH=(170, 122, 66), BRN=(66, 44, 32), LEA=(104, 66, 42), WOOD=(136, 92, 54), MET=(122, 112, 100), TAS=(122, 40, 32), CUSH=((92, 72, 56), (170, 146, 110), (118, 54, 40))),
 'anjom_boy': dict(RED=(154, 34, 34), DRED=(104, 22, 28), CREAM=(236, 214, 168), IND=(28, 58, 104), OCH=(218, 160, 62), BRN=(66, 34, 26), LEA=(98, 44, 32), WOOD=(140, 34, 28), MET=(214, 164, 72), TAS=(172, 30, 34), CUSH=((28, 82, 88), (232, 200, 130), (150, 30, 44)))}
for name, C in SET.items():
    globals().update(C); rich = name.endswith('boy'); rng = np.random.default_rng(5); im = Image.new('RGB', (N * S, N * S), BRN); d = ImageDraw.Draw(im)
    R = lambda x0, y0, x1, y1, c: d.rectangle([x0 * S, y0 * S, x1 * S - 1, y1 * S - 1], fill=c)
    def pline(pts, w, c):
        p = [(x * S, y * S) for x, y in pts]; d.line(p, fill=c, width=int(w * S), joint='curve'); r = w * S / 2
        for x, y in (p[0], p[-1]): d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    def horn(cx, cy, k, up, w, c):
        """qo'chqor shoxi"""
        for g in (-1, 1):
            t = np.linspace(0, 1, 40); a = np.pi * (1.0 - 2.35 * t); r = k * .42 * (1 - .72 * t); pline([(cx + g * (k * .46 + r_ * np.cos(a_)), cy - up * (k * .55 + r_ * np.sin(a_))) for r_, a_ in zip(r, a)], w, c)
        pline([(cx, cy + up * k * .35), (cx, cy - up * k * .62)], w, c)
    def dia(cx, cy, a, b, c): d.polygon([(cx * S, (cy - b) * S), ((cx + a) * S, cy * S), (cx * S, (cy + b) * S), ((cx - a) * S, cy * S)], fill=c)
    def disc(cx, cy, r, c): d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=c)
    def zig(x0, x1, y, h, step, c):
        n = int(round((x1 - x0) / step)); st = (x1 - x0) / n
        for i in range(n): d.polygon([((x0 + i * st) * S, (y + h) * S), ((x0 + (i + .5) * st) * S, y * S), ((x0 + (i + 1) * st) * S, (y + h) * S)], fill=c)
    # A: ko'rpacha (yopinchiq) 0..1024 x 0..440: x bo'yicha chapdan o'ngga ot ustidan o'tadi, y bo'yicha old-orqa
    R(0, 0, 1024, 440, RED); B_ = ((0, 12, BRN), (12, 22, OCH), (22, 50, IND), (50, 58, CREAM)) if rich else ((0, 10, BRN), (10, 34, DRED), (34, 42, CREAM), (42, 48, IND))
    for a, b, c in B_: R(a, a, 1024 - a, b, c); R(a, 440 - b, 1024 - a, 440 - a, c); R(a, a, b, 440 - a, c); R(1024 - b, a, 1024 - a, 440 - a, c)
    if rich:
        for i in range(27): dia(36 + i * 36.6, 36, 11, 9, CREAM); dia(36 + i * 36.6, 404, 11, 9, CREAM); dia(36 + i * 36.6, 36, 5, 4, RED); dia(36 + i * 36.6, 404, 5, 4, RED)
        for i in range(10): dia(36, 72 + i * 33, 9, 11, CREAM); dia(988, 72 + i * 33, 9, 11, CREAM)
        for cx in (150, 874):
            dia(cx, 220, 84, 132, DRED); dia(cx, 220, 72, 114, OCH); dia(cx, 220, 65, 103, IND); horn(cx, 200, 56, 1, 8, CREAM); horn(cx, 240, 56, -1, 8, CREAM); dia(cx, 220, 13, 15, RED)
            ox = 88 if cx < 512 else 936
            for yy in (92, 348): dia(ox, yy, 16, 22, OCH); dia(ox, yy, 10, 14, IND); dia(ox, yy, 4, 6, CREAM)
        for cx in (290, 512, 734): dia(cx, 220, 54, 90, IND); dia(cx, 220, 46, 78, CREAM); dia(cx, 220, 38, 66, DRED); horn(cx, 208, 34, 1, 5, OCH); horn(cx, 232, 34, -1, 5, OCH)
        for cx in (400, 624): horn(cx, 110, 36, -1, 6, CREAM); horn(cx, 330, 36, 1, 6, CREAM)
    else:
        zig(48, 976, 48, 14, 32, IND); zig(48, 976, 378, 14, 32, IND)
        for cx in (150, 874): dia(cx, 220, 62, 100, DRED); dia(cx, 220, 52, 84, CREAM); dia(cx, 220, 44, 72, IND); horn(cx, 208, 38, 1, 6, CREAM); horn(cx, 232, 38, -1, 6, CREAM)
        for cx in (320, 512, 704): dia(cx, 220, 30, 48, DRED); dia(cx, 220, 20, 33, OCH)
    # B: to'qim 0..512 x 440..700
    R(0, 440, 512, 700, LEA); tc = OCH if rich else CREAM
    for a, b, c in ((6, 10, tc), (16, 19, tc)): R(a, 440 + a, 512 - a, 440 + b, c); R(a, 700 - b, 512 - a, 700 - a, c); R(a, 440 + a, b, 700 - a, c); R(512 - b, 440 + a, 512 - a, 700 - a, c)
    for cx in (84, 428):
        horn(cx, 556, 44, 1, 5 if rich else 4, tc); horn(cx, 584, 44, -1, 5 if rich else 4, tc)
        if rich: dia(cx, 570, 9, 11, CREAM)
    # C: yog'och 512..768 x 440..700
    R(512, 440, 768, 700, WOOD)
    if rich:
        for i in range(5): x = 536 + i * 52; dia(x, 570, 20, 30, OCH); dia(x, 570, 14, 22, IND); dia(x, 570, 5, 8, CREAM); disc(x + 26, 520, 6, OCH); disc(x + 26, 620, 6, OCH)
        R(512, 468, 768, 474, OCH); R(512, 666, 768, 672, OCH); R(512, 440, 768, 456, (232, 222, 200)); R(512, 684, 768, 700, (232, 222, 200))
    # D: o'rindiq ko'rpachasi 768..1024 x 440..700
    x = 768; k = 0; q = CUSH; pat = [(q[0], 20), (q[1], 5), (q[2], 16), (q[1], 5)] if rich else [(q[0], 26), (q[2], 6)]
    while x < 1024: c, w = pat[k % len(pat)]; R(x, 440, min(x + w, 1024), 700, c); x += w; k += 1
    # E: naqshli tasma, E2: oddiy charm tasma
    R(0, 700, 1024, 756, DRED if rich else LEA); R(0, 700, 1024, 707, OCH if rich else BRN); R(0, 749, 1024, 756, OCH if rich else BRN)
    for i in range(32):
        if rich: dia(16 + i * 32, 728, 13, 15, CREAM if i % 2 else IND); dia(16 + i * 32, 728, 6, 7, RED)
        else: disc(16 + i * 32, 728, 4.5, MET)
    R(0, 756, 1024, 792, LEA); R(0, 756, 1024, 760, BRN); R(0, 788, 1024, 792, BRN)
    # F metall, G eshilgan jilov, H popuk, I tumor
    R(0, 800, 256, 1024, MET); R(256, 800, 512, 1024, (128, 84, 52) if not rich else (150, 60, 44)); R(512, 800, 768, 1024, TAS); R(768, 800, 1024, 1024, MET)
    for i in range(3): r = 96 - i * 30; d.polygon([(896 * S, (912 - r) * S), ((896 + r) * S, (912 + r * .8) * S), ((896 - r) * S, (912 + r * .8) * S)], fill=[BRN, MET, (30, 96, 104) if rich else DRED][i])
    a = np.asarray(im, np.float32).reshape(N, S, N, S, 3).mean((1, 3)) / 255; a = a ** 2.2; Y, X = np.mgrid[0:N, 0:N].astype(np.float32)
    def nz(fx, fy, s): n = np.random.default_rng(s).standard_normal((N, N)).astype(np.float32); n = gaussian_filter(n, (fy, fx), mode='wrap'); return n / n.std()
    m = np.ones((N, N), np.float32); reg = lambda x0, y0, x1, y1: (slice(y0, y1), slice(x0, x1))
    q = reg(0, 0, 1024, 440); m[q] = (1 + .07 * nz(1.2, 1.2, 1) + .06 * nz(9, 9, 2) + .05 * nz(1, 5, 3))[q]; edge = np.abs(X - 511.5) / 512; m[q] *= (1.08 - .30 * np.clip(edge, 0, 1) ** 2.4)[q]
    sh = np.exp(-(np.maximum(np.maximum(np.abs(X - 512) - 330, np.abs(Y - 220) - 150), 0) / 16) ** 2); ins = (np.abs(X - 512) < 330) & (np.abs(Y - 220) < 150); m[q] *= (1 - .42 * np.where(ins, 0, sh))[q]        # to'qim soyasi
    q = reg(0, 440, 512, 700); m[q] = (1 + .09 * nz(10, 14, 9) + .05 * nz(1.5, 1.5, 10) + .03 * nz(3, 12, 11))[q] * (1.10 - .34 * np.clip(np.abs(X - 256) / 256, 0, 1) ** 2.2)[q]
    q = reg(512, 440, 768, 700); m[q] = (1 + (nz(40, 1.6, 7) * .11 + nz(60, 5, 8) * .09) * (.5 if rich else 1))[q]
    q = reg(768, 440, 1024, 700); quilt = .86 + .20 * np.abs(np.sin((Y - 440) * np.pi / 43)) ** .5; m[q] = (quilt * (1 + .05 * np.sin(Y * 2.1) + .05 * nz(1, 3, 4) + .05 * nz(20, 20, 5)))[q]
    q = reg(0, 700, 1024, 792); m[q] = (1 + .05 * np.sin(X * 1.9) * (1 if rich else .3) + .06 * nz(1.2, 1.2, 12) + .05 * nz(12, 3, 18))[q]
    w = (Y - 800) / 224; q = reg(0, 800, 256, 1024); m[q] = ((.62 + .75 * np.exp(-((w - .30) / .13) ** 2) + .25 * np.exp(-((w - .78) / .05) ** 2)) * (1 + .05 * nz(6, 2, 13)))[q]
    q = reg(256, 800, 512, 1024); m[q] = (.78 + .36 * np.abs(np.sin((X * .5 + Y) * np.pi / 16)) + .05 * nz(1, 1, 14))[q]
    q = reg(512, 800, 768, 1024); m[q] = ((1.15 - .55 * w) * (1 + .20 * np.tanh(nz(1.3, 30, 15))))[q]; q = reg(768, 800, 1024, 1024); m[q] = (.95 + .08 * nz(3, 3, 16))[q]
    a = np.clip(a * m[..., None], 0, 1) ** (1 / 2.2); Image.fromarray((a * 255 + .5).astype(np.uint8)).save(OUT + name + '.png', optimize=True); print(name)
