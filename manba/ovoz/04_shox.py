"""Muqaddimadagi uzoq shox (karnay) ovozi: yozuv emas, shu yerda hisoblanadi, shuning uchun litsenziyasi yo'q.
  python3 manba/ovoz/04_shox.py     (numpy, ffmpeg)"""
import os
import subprocess

import numpy as np

N = 44100
t = lambda s: np.arange(int(N * s)) / N
rng = np.random.default_rng(5)


def shox(asos, uzun):
    """Mis puflama: boshida past va xira, kuchaygan sari yuqori tovushlari ochiladi."""
    x = t(uzun)
    kuch = np.clip(x / 0.32, 0, 1) ** 1.4 * np.clip((uzun - x) / 0.55, 0, 1)
    balandlik = asos * (1 - 0.06 * np.exp(-x / 0.11)) * (1 + 0.004 * np.sin(2 * np.pi * 4.7 * x) * np.clip(x - 0.6, 0, 1))
    faza = 2 * np.pi * np.cumsum(balandlik) / N
    out = np.zeros_like(x)
    for k in range(1, 15):
        ochiq = np.exp(-k / (1.6 + 4.2 * kuch))
        out += ochiq * np.sin(k * faza + rng.uniform(0, 6.28)) / (1 + 0.15 * k)
    shamol = np.convolve(rng.normal(size=x.size), np.ones(24) / 24, "same")
    return (out + 0.10 * shamol) * kuch


jim = np.zeros(int(N * 0.12))
ovoz = np.concatenate([shox(98.0, 1.5), jim, shox(146.8, 2.4), np.zeros(int(N * 2.2))])
# Cho'l: uzoqdan keladi, baland tovushlari yo'lda yutiladi, tepalardan qaytadi
iz = rng.normal(size=int(N * 2.0)) * np.exp(-t(2.0) / 0.55)
iz[: int(N * 0.03)] = 0
n = ovoz.size + iz.size
spektr = np.fft.rfft(ovoz, n)
f = np.fft.rfftfreq(n, 1 / N)
uzoq = 1 / (1 + (f / 900.0) ** 2)
hol = np.fft.irfft(spektr * uzoq, n)
ho = np.fft.irfft(spektr * np.fft.rfft(iz, n) * uzoq, n)
s = hol + 0.9 * ho / np.abs(ho).max() * np.abs(hol).max()
s = s[: int(N * 5.6)]
s[-N // 2:] *= np.linspace(1, 0, N // 2)
s = (s / np.abs(s).max() * 0.8 * 32767).astype("<i2")
chiq = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../game/assets/ovoz/tovush/shox.ogg")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(N), "-ac", "1", "-i", "-", "-c:a", "libvorbis", "-q:a", "3", chiq], input=s.tobytes(), check=True)
print("shox.ogg", os.path.getsize(chiq) // 1024, "KB")
