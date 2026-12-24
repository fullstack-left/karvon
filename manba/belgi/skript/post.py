# Xom renderni belgiga aylantiradi: qo'lda chizilgandek silliqlash, kontrast, ingichka to'q hoshiya, zaif soya, 256 px.
import sys, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
XOM, CHIQ = '/tmp/belgi', os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOY, TOL = 256, 216


ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def kuwahara(c, r=2):
    f = c.astype(np.float32); s = f * f; k = (r + 1, r + 1); best = None; out = None
    for ax, ay in ((0, 0), (r, 0), (0, r), (r, r)):
        m = cv2.blur(f, k, anchor=(ax, ay), borderType=cv2.BORDER_REFLECT); v = (cv2.blur(s, k, anchor=(ax, ay), borderType=cv2.BORDER_REFLECT) - m * m).sum(2)
        if best is None: best, out = v, m
        else:
            q = v < best; best = np.where(q, v, best); out = np.where(q[..., None], m, out)
    return out


def ishla(nom):
    a = cv2.imread(f'{XOM}/{nom}.png', -1).astype(np.float32) / 65535
    a = a[..., [2, 1, 0, 3]]; ob = a[..., 3]; n = len(ob); sh = np.zeros((n, n), np.float32); npz = f'{XOM}/{nom}.npz'
    if os.path.exists(npz):  # yerdagi soya: uzun (yumshoq) va tagidagi (to'q)
        z = np.load(npz); h = z['h'].reshape(-1, 3).mean(1)
        def qat(p, k, s, kuch):
            q = np.zeros((n, n), np.uint8)
            for t in np.round(p.reshape(-1, 3, 2)[k] * n * 16).astype(np.int32): cv2.fillConvexPoly(q, t, 255, cv2.LINE_AA, 4)
            return cv2.GaussianBlur(q.astype(np.float32) / 255, (0, 0), s * n / 384) * kuch
        sh = 1 - (1 - qat(z['uz'], h < 9, 9, .42)) * (1 - qat(z['uz'], h < .35, 4, .35)) * (1 - qat(z['tik'], h < .16, 5, .5))
    c = a[..., :3].copy()
    # predmet rangini chetga cho'zamiz (soya rangi aralashmasin)
    w = (ob > .9).astype(np.float32); bl = cv2.GaussianBlur(c * w[..., None], (0, 0), 3); bw = cv2.GaussianBlur(w, (0, 0), 3)[..., None]
    c = np.where(w[..., None] > 0, c, bl / np.maximum(bw, 1e-3))
    k = kuwahara(c, 2); c = c * .55 + k * .45
    w3 = cv2.GaussianBlur(ob, (0, 0), 14)[..., None]
    c = c + .30 * (c - cv2.GaussianBlur(c * ob[..., None], (0, 0), 14) / np.maximum(w3, .05)) * ob[..., None]   # hajm kontrasti
    c = c + .55 * (c - cv2.GaussianBlur(c, (0, 0), 1.3))
    c = np.clip(c, 0, 1); y = c @ np.array([.3, .59, .11], np.float32)
    c = np.clip(y[..., None] + (c - y[..., None]) * 1.14, 0, 1)
    c = c * .72 + (c * c * (3 - 2 * c)) * .28
    # kadr: predmet 216 px ga
    tur = open(f'{XOM}/{nom}.tur').read() if os.path.exists(f'{XOM}/{nom}.tur') else 'yer'
    if tur == 'byust':  # ko'krakdan pasti oval bo'lib so'nadi
        v, u = (np.mgrid[0:n, 0:n] + .5) / n; ob = ob * (1 - ss(v + .11 * ((u - .5) / .4) ** 2, .84, .955)) * ss(u, .045, .10) * (1 - ss(u, .90, .955))
        ob = ob.astype(np.float32)
    ys, xs = np.where(ob > .3); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    if tur == 'byust': y1 = max(y1, int(n * .93))
    m = TOL / max(x1 - x0, y1 - y0); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    M = np.array([[m, 0, BOY / 2 - cx * m], [0, m, BOY / 2 - cy * m]], np.float32)
    kich = lambda z: cv2.warpAffine(cv2.GaussianBlur(z, (0, 0), max(.01, .42 / m - .25)) if m < .95 else z, M, (BOY, BOY), flags=cv2.INTER_CUBIC, borderValue=0)
    pm = np.clip(kich(np.dstack([c * ob[..., None], ob])), 0, 1); s = np.clip(kich(sh.astype(np.float32)), 0, 1)
    o = pm[..., 3]
    # soya: zaif, katak chetiga yetmay so'nadi
    yy, xx = np.mgrid[0:BOY, 0:BOY]; ch = np.minimum.reduce([xx, yy, BOY - 1 - xx, BOY - 1 - yy]) / 26.
    if tur == 'osma': s = np.roll(cv2.GaussianBlur(o, (0, 0), 5), (6, 5), (0, 1)) * .42   # osma predmet: orqasiga yengil soya
    s = cv2.GaussianBlur(s, (0, 0), 1.6) * np.clip(ch, 0, 1) ** 1.3 * .8
    h = np.clip(cv2.GaussianBlur(cv2.dilate(o, np.ones((3, 3))), (0, 0), 1.1) * 1.05, 0, 1) * .62   # hoshiya
    ta = 1 - (1 - s) * (1 - h); tr = np.array([.085, .05, .03], np.float32)
    A = o + ta * (1 - o); C = (pm[..., :3] + tr * (ta * (1 - o))[..., None]) / np.maximum(A, 1e-4)[..., None]
    A[A < .012] = 0
    Image.fromarray((np.dstack([np.clip(C, 0, 1), A]) * 255 + .5).astype(np.uint8), 'RGBA').save(f'{CHIQ}/{nom}.png', optimize=True)


def katak(im, b, fon):
    z = Image.new('RGBA', (b, b), fon); i = im.resize((b, b), Image.LANCZOS); z.alpha_composite(i); return z


def varaq(noml, yol, ust=5, katta=200):
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13); W, H = katta + 84, katta + 26
    q = (len(noml) + ust - 1) // ust; v = Image.new('RGBA', (W * ust + 8, H * q + 8), (24, 20, 17, 255)); d = ImageDraw.Draw(v)
    for i, n in enumerate(noml):
        x, y = 8 + i % ust * W, 8 + i // ust * H; p = f'{CHIQ}/{n}.png'
        d.text((x, y + katta + 3), n, (240, 225, 195), font=f)
        if not os.path.exists(p): continue
        im = Image.open(p).convert('RGBA'); T, O = (74, 52, 36, 255), (226, 212, 184, 255)
        v.paste(katak(im, katta, T if i % 2 == 0 else (150, 118, 84, 255)), (x, y))
        v.paste(katak(im, 72, T), (x + katta + 4, y)); v.paste(katak(im, 72, O), (x + katta + 4, y + 76))
    v.convert('RGB').save(yol)


if __name__ == '__main__':
    n = sys.argv[2:]
    if sys.argv[1] == 'post':
        for x in n:
            if os.path.exists(f'{XOM}/{x}.png'): ishla(x)
    else: varaq(n, sys.argv[1], 5 if len(n) > 4 else 2)
