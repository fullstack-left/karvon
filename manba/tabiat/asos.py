"""Takrorlanadigan (chetlari ulanadigan) shovqin va relyef yordamchilari. Hammasi numpy, urug'i aniq."""
import numpy as np
from scipy import fft
from scipy.ndimage import gaussian_filter

N = 1024  # nuqta
ENI = 4.0  # metr: bitta takror
M = N / ENI  # nuqta / metr


def chastota(n=N):
    f = np.fft.fftfreq(n) * n
    return np.meshgrid(f, f)  # bir takrordagi to'lqinlar soni: x, y


def shovqin(urug, past, yuqori, qiya=1.0, n=N):
    """Fraktal shovqin: takrorda `past`..`yuqori` ta to'lqin, o'rtachasi 0, yoyilishi 1."""
    fx, fy = chastota(n)
    k = np.hypot(fx, fy)
    kuch = np.where((k >= past) & (k <= yuqori), 1.0 / np.maximum(k, 1) ** (qiya + 1.0), 0)
    oq = fft.fft2(np.random.default_rng(urug).standard_normal((n, n)))
    a = fft.ifft2(oq * kuch).real
    return (a - a.mean()) / a.std()


def yumshoq(a, s):
    return gaussian_filter(a, s, mode="wrap")


def silliq(a, b, t):
    t = np.clip((t - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def tekisla(a, metr):
    """`metr` dan yirik dog'larni olib tashlaydi: uzoqda takror naqsh ko'rinmaydi."""
    keng = yumshoq(a, metr * M / 2.5 if a.ndim == 2 else (metr * M / 2.5, metr * M / 2.5, 0))
    return a - keng + a.mean(axis=(0, 1))


def normal(h):
    """h metrda. Rasm x o'ngga, y pastga: dunyoda x sharqqa, z janubga."""
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * M / 2
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * M / 2
    d = np.sqrt(gx * gx + gy * gy + 1)
    return -gx / d, -gy / d


def soya(h, radius=(0.02, 0.06, 0.18), kuch=1.0):
    """Chuqurchalardagi yumshoq soya, 0..1."""
    s = np.zeros_like(h)
    for r in radius:
        s += np.clip((yumshoq(h, r * M) - h) / r, 0, None)
    return np.exp(-kuch * 2.2 * s)


def rang(*sekin):
    """sRGB 0..255 -> 0..1"""
    return np.array(sekin, float) / 255.0


def aralash(a, b, t):
    t = np.asarray(t)[..., None]
    return a * (1 - t) + b * t


def voronoy(nuqta, n=N):
    """Har nuqta uchun eng yaqin uchta markazgacha masofa (nuqta birligida) va eng yaqinining raqami."""
    from scipy.spatial import cKDTree

    hammasi = np.concatenate([nuqta + [i * n, j * n] for i in (0, -1, 1) for j in (0, -1, 1)])
    y, x = np.mgrid[0:n, 0:n]
    d, k = cKDTree(hammasi).query(np.stack([x.ravel(), y.ravel()], 1), k=3)
    return d.reshape(n, n, 3), k[:, 0].reshape(n, n) % len(nuqta), k.reshape(n, n, 3) % len(nuqta), hammasi, k.reshape(n, n, 3)


def sochma(urug, soni, oraliq, n=N):
    """Bir-biriga `oraliq` dan yaqin turmaydigan tasodifiy nuqtalar."""
    r = np.random.default_rng(urug)
    katak = {}
    chiq = []
    c = max(oraliq, 1.0)
    g = int(n // c)
    c = n / g
    for _ in range(soni * 30):
        p = r.random(2) * n
        i, j = int(p[0] / c) % g, int(p[1] / c) % g
        yaqin = False
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                for q in katak.get(((i + di) % g, (j + dj) % g), ()):
                    d = np.abs(p - q)
                    d = np.minimum(d, n - d)
                    if d @ d < oraliq * oraliq:
                        yaqin = True
        if not yaqin:
            katak.setdefault((i, j), []).append(p)
            chiq.append(p)
            if len(chiq) >= soni:
                break
    return np.array(chiq)
