"""Uchburchaklarni tekstura tekisligiga chizish (numpy): nuqta qiymatlarini har pikselga yoyadi."""
import numpy as np
from scipy import ndimage as nd


def raster(uv, F, A, w, h):
    """uv: (n,2) piksel; F: uchburchaklar; A: (n,k) qiymatlar -> (h,w,k), niqob."""
    out, bor = np.zeros((h, w, A.shape[1]), "f4"), np.zeros((h, w), bool)
    for t in F:
        p = uv[t]
        x0, y0 = np.floor(p.min(0) - 0.5).astype(int)
        x1, y1 = np.ceil(p.max(0) + 0.5).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, w - 1), min(y1, h - 1)
        if x1 < x0 or y1 < y0:
            continue
        a, b, c = p
        d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-9:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        l1 = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) / d
        l2 = ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / d
        l0 = 1 - l1 - l2
        m = (l0 >= -0.02) & (l1 >= -0.02) & (l2 >= -0.02)
        if m.any():
            q = l0[m][:, None] * A[t[0]] + l1[m][:, None] * A[t[1]] + l2[m][:, None] * A[t[2]]
            out[y0:y1 + 1, x0:x1 + 1][m] = q
            bor[y0:y1 + 1, x0:x1 + 1][m] = True
    return out, bor


def toldir(im, bor):
    """Chetdagi bo'sh piksellarni eng yaqin rang bilan to'ldiradi (chok ko'rinmasin)."""
    i = nd.distance_transform_edt(~bor, return_distances=False, return_indices=True)
    return im[tuple(i)]


def normal(P, F):
    n = np.zeros_like(P)
    c = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    for k in range(3):
        np.add.at(n, F[:, k], c)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def uchburchak(yuz):
    return np.array([t for f in yuz for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))], int)
