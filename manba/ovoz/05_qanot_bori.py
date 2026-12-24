"""Yo'ldagi ikki tovush: ko'tarilgan qushlar qanoti va uzoqdagi bo'rilar. Yozuv emas, shu yerda hisoblanadi.
  python3 manba/ovoz/05_qanot_bori.py     (numpy, ffmpeg)"""
import os
import subprocess

import numpy as np

N = 44100
rng = np.random.default_rng(11)


def t(s):
    return np.arange(int(N * s)) / N


def suz(x, past, yuqori):
    """Shu ikki chastota orasini qoldiradi (yumshoq chekka)."""
    f = np.fft.rfftfreq(x.size, 1 / N)
    k = 1 / (1 + (past / np.maximum(f, 1)) ** 4) / (1 + (f / yuqori) ** 4)
    return np.fft.irfft(np.fft.rfft(x) * k, x.size)


def yoz(nom, s, sifat="3"):
    s = (s / np.abs(s).max() * 0.8 * 32767).astype("<i2")
    chiq = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../game/assets/ovoz/tovush", nom)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(N), "-ac", "1", "-i", "-", "-c:a", "libvorbis", "-q:a", sifat, chiq],
                   input=s.tobytes(), check=True)
    print(nom, os.path.getsize(chiq) // 1024, "KB")


def qanot():
    """O'n olti qush: har qoqish qisqa, yumshoq shamol; hammasi bir lahzada boshlab, uzoqlashadi."""
    x = np.zeros(int(N * 3.4))
    for _ in range(16):
        bosh, tez, kuch = rng.uniform(0, 0.75), rng.uniform(11.5, 15.5), rng.uniform(0.4, 1.0)
        u = bosh
        while u < 3.1:
            d = int(N * rng.uniform(0.032, 0.050))
            i = int(u * N)
            zarb = rng.normal(size=d) * np.hanning(d) ** 1.5
            x[i:i + d] += zarb[: max(0, x.size - i)] * kuch * np.exp(-(u - bosh) * 1.25)
            u += 1 / tez * rng.uniform(0.93, 1.07)
            tez = max(9.0, tez - 0.10)
    s = suz(x, 260, 3400) + 0.5 * suz(x, 90, 420)
    s[-N // 3:] *= np.linspace(1, 0, N // 3)
    yoz("qanot.ogg", s)


def uvlash(asos, uzun, kech):
    """Bitta bo'ri: past boshlanib ko'tariladi, uzoq turadi, oxirida pasayadi."""
    x = t(uzun)
    p = x / uzun
    egri = np.interp(p, [0, 0.10, 0.22, 0.62, 0.86, 1], [0.62, 0.86, 1.0, 1.03, 0.90, 0.70])
    egri = np.convolve(np.pad(egri, 2000, "edge"), np.hanning(4001) / np.hanning(4001).sum(), "same")[2000:-2000]
    f = asos * egri * (1 + 0.010 * np.sin(2 * np.pi * 5.1 * x) * np.clip(p * 3 - 1, 0, 1))
    faza = 2 * np.pi * np.cumsum(f) / N
    kuch = np.clip(p / 0.12, 0, 1) ** 1.3 * np.clip((1 - p) / 0.25, 0, 1) ** 1.2
    s = np.sin(faza) + 0.42 * np.sin(2 * faza + 0.4) * kuch + 0.16 * np.sin(3 * faza + 1.1) * kuch + 0.05 * np.sin(4 * faza)
    s = s * kuch + suz(rng.normal(size=x.size), 400, 2200) * 0.05 * kuch
    return np.concatenate([np.zeros(int(N * kech)), s])


def bori():
    ovozlar = [(uvlash(430, 3.3, 0.0), 1.0), (uvlash(505, 2.6, 1.5), 0.6), (uvlash(362, 3.0, 2.5), 0.5)]
    n = int(N * 7.6)
    x = np.zeros(n)
    for o, k in ovozlar:
        x[: o.size] += o * k
    iz = rng.normal(size=int(N * 2.4)) * np.exp(-t(2.4) / 0.7)
    iz[: int(N * 0.06)] = 0
    m = n + iz.size
    f = np.fft.rfftfreq(m, 1 / N)
    uzoq = 1 / (1 + (f / 1100.0) ** 2)
    hol = np.fft.irfft(np.fft.rfft(x, m) * uzoq, m)
    ho = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(iz, m) * uzoq, m)
    s = (hol + 1.1 * ho / np.abs(ho).max() * np.abs(hol).max())[:n]
    s[-N:] *= np.linspace(1, 0, N)
    yoz("bori.ogg", s)


qanot()
bori()
