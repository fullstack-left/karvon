"""Umumiy yordamchilar: o'qish, filtr, sikl, o'lchov, saqlash (numpy/scipy + ffmpeg)."""
import subprocess, json, re, os, sys
import numpy as np
from scipy import signal
DL = os.environ.get("OVOZ_DL", "/tmp/ovoz_dl")
OUT = os.environ.get("OVOZ_OUT", "/home/claude/sanat/ovoz")
SR = 44100

def oqi(path, sr=SR, ch=1, a=None, b=None):
    """Istalgan audio faylni float32 qilib o'qiydi. ch=1 -> (n,), ch=2 -> (n,2)."""
    cmd = ["ffmpeg", "-v", "error"]
    if a is not None: cmd += ["-ss", str(a)]
    if b is not None: cmd += ["-to", str(b)]
    cmd += ["-i", path, "-ac", str(ch), "-ar", str(sr), "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(cmd, stdout=subprocess.PIPE, check=True).stdout, np.float32).astype(np.float64)
    return x.reshape(-1, 2) if ch == 2 else x

def db(x): return 10 ** (x / 20)
def rms(x): return np.sqrt(np.mean(np.square(x)) + 1e-20)

def filtr(x, tur, f, sr=SR, n=2):
    sos = signal.butter(n, f, tur, fs=sr, output="sos")
    return signal.sosfiltfilt(sos, x, axis=0) if len(x) > 60 else x

def shelf(x, f0, gain_db, sr=SR, tur="high", Q=0.707):
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f0 / sr; c = np.cos(w); al = np.sin(w) / (2 * Q); r = 2 * np.sqrt(A) * al
    if tur == "high":
        b = [A*((A+1)+(A-1)*c+r), -2*A*((A-1)+(A+1)*c), A*((A+1)+(A-1)*c-r)]; a = [(A+1)-(A-1)*c+r, 2*((A-1)-(A+1)*c), (A+1)-(A-1)*c-r]
    else:
        b = [A*((A+1)-(A-1)*c+r), 2*A*((A-1)-(A+1)*c), A*((A+1)-(A-1)*c-r)]; a = [(A+1)+(A-1)*c+r, -2*((A-1)+(A+1)*c), (A+1)+(A-1)*c-r]
    return signal.lfilter(np.array(b)/a[0], np.array(a)/a[0], x, axis=0)

def peak(x, f0, gain_db, Q=1.0, sr=SR):
    A = 10 ** (gain_db / 40); w = 2*np.pi*f0/sr; al = np.sin(w)/(2*Q); c = np.cos(w)
    b = np.array([1+al*A, -2*c, 1-al*A]); a = np.array([1+al/A, -2*c, 1-al/A])
    return signal.lfilter(b/a[0], a/a[0], x, axis=0)

def fade(x, kir=0.002, chiq=0.02, sr=SR):
    x = x.copy(); n = int(kir*sr); m = int(chiq*sr)
    env = np.ones(len(x))
    if n: env[:n] = 0.5 - 0.5*np.cos(np.pi*np.arange(n)/n)
    if m: env[-m:] *= 0.5 + 0.5*np.cos(np.pi*np.arange(m)/m)
    return x*env[:, None] if x.ndim == 2 else x*env

def tezlik(x, r):
    """Pitch/tezlikni r marta o'zgartiradi (qayta namunalash)."""
    n = int(len(x)/r); t = np.arange(n)*r
    from scipy.interpolate import CubicSpline
    return CubicSpline(np.arange(len(x)), x)(t)

def shovqin_kamaytir(x, namuna, sr=SR, kuch=1.0, pol=0.12, nper=2048):
    """Yozuvdagi doimiy fon shovqinini spektral ayirish bilan kamaytiradi (namuna: faqat fon bo'lagi)."""
    f, t, X = signal.stft(x, sr, nperseg=nper, noverlap=nper*3//4)
    _, _, N = signal.stft(namuna, sr, nperseg=nper, noverlap=nper*3//4)
    n = np.mean(np.abs(N), axis=1, keepdims=True)
    g = np.clip(1 - kuch*1.5*n/(np.abs(X)+1e-12), pol, 1)
    from scipy.ndimage import uniform_filter
    g = uniform_filter(g, (5, 3))
    _, y = signal.istft(X*g, sr, nperseg=nper, noverlap=nper*3//4)
    return y[:len(x)] if len(y) >= len(x) else np.pad(y, (0, len(x)-len(y)))

def tovush_aks(sr=SR, rt=0.35, n_early=9, yorqin=5000, seed=1, uzoq=0.03, stereo=False):
    """Ochiq maydon / hovli uchun qisqa impuls javobi: bir nechta erta qaytish + tarqoq, qorayib boruvchi dum."""
    rng = np.random.default_rng(seed); n = int(sr*rt*1.4); chs = 2 if stereo else 1
    ir = np.zeros((n, chs))
    for c in range(chs):
        nz = rng.standard_normal(n)*10**(-3*np.arange(n)/(rt*sr))
        lo = signal.lfilter(*signal.butter(1, yorqin/4, fs=sr), nz); hi = signal.lfilter(*signal.butter(1, yorqin, fs=sr), nz)
        k = np.exp(-np.arange(n)/(0.12*sr)); d = hi*k + lo*(1-k)*1.6
        d[:int(uzoq*sr)] *= np.linspace(0, 1, int(uzoq*sr))**2
        ir[:, c] = d/np.sqrt(np.sum(d**2))
        for _ in range(n_early):
            i = int(rng.uniform(0.006, 0.075)*sr); ir[i, c] += rng.choice([-1, 1])*rng.uniform(.12, .45)*np.exp(-i/(0.04*sr))
    return ir if stereo else ir[:, 0]

def aks(x, ir, nam=0.2, dum=True):
    y = signal.fftconvolve(x, ir) if x.ndim == 1 else np.stack([signal.fftconvolve(x[:, c], ir[:, c]) for c in range(2)], 1)
    z = np.zeros_like(y); z[:len(x)] = x
    y = z + nam*y
    return y if dum else y[:len(x)]

def sikl(x, sek=1.5, sr=SR):
    """Uzluksiz sikl: oxirgi `sek` bo'lakni boshiga teng quvvatli o'tish bilan qo'shadi. Natija oxiri -> boshi uzluksiz."""
    n = int(sek*sr); a = x[:n]; b = x[-n:]; t = np.linspace(0, np.pi/2, n)
    if x.ndim == 2: t = t[:, None]
    # moslik (korrelyatsiya) yuqori bo'lsa chiziqli, past bo'lsa teng quvvatli
    y = x[:-n].copy(); y[:n] = a*np.sin(t) + b*np.cos(t); return y

# ---------- o'lchov ----------
def K(x, sr):
    x = shelf(x, 1681.97, 4.0, sr, "high", 0.7072); return signal.lfilter(*signal.butter(2, 38.13, "high", fs=sr), x, axis=0)

def lufs(x, sr=SR):
    """BS.1770 (gate bilan). Qisqa tovushlarda (<0.4 s) butun fayl bitta blok sifatida olinadi."""
    y = K(x if x.ndim == 2 else x[:, None], sr); n = int(.4*sr); h = n//4
    if len(y) <= n: return -0.691 + 10*np.log10(np.sum(np.mean(y**2, 0)) + 1e-20)
    p = np.array([np.sum(np.mean(y[i:i+n]**2, 0)) for i in range(0, len(y)-n+1, h)])
    L = -0.691 + 10*np.log10(p+1e-20); g = p[L > -70]
    if not len(g): return -99.
    r = -0.691 + 10*np.log10(np.mean(g)) - 10; g = p[(L > -70) & (L > r)]
    return -0.691 + 10*np.log10(np.mean(g))

def lufs_max(x, sr=SR):
    """Eng baland 400 ms bo'lak (momentary max): bir martalik tovushlarni tenglash uchun."""
    y = K(x if x.ndim == 2 else x[:, None], sr); n = int(.4*sr)
    p = np.sum(y**2, 1); c = np.concatenate([[0], np.cumsum(np.pad(p, (0, n)))]); return -0.691 + 10*np.log10(np.max(c[n:]-c[:-n])/n + 1e-20)

def cheklagich(x, chek_db=-1.5, sr=SR):
    """Yumshoq cho'qqi cheklagich (4x oversampling true-peak ga yaqin)."""
    c = db(chek_db); m = np.abs(x) if x.ndim == 1 else np.max(np.abs(x), 1)
    up = np.abs(signal.resample_poly(x, 4, 1, axis=0)); up = up if up.ndim == 1 else up.max(1)
    m = np.maximum(m, up[:len(m)*4].reshape(-1, 4).max(1))
    if m.max() <= c: return x
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    g = np.minimum(1, c/np.maximum(m, 1e-9)); w = int(.004*sr)|1
    g = uniform_filter1d(minimum_filter1d(g, w), w)
    return x*(g if x.ndim == 1 else g[:, None])

def saqla(x, nom, sr=SR, q=5, maqsad=None, usul="max", chek=-1.5, tag=None):
    """maqsad: LUFS. usul 'max' = eng baland 400 ms, 'int' = butun fayl (sikl, musiqa)."""
    x = x - np.mean(x, axis=0)
    if maqsad is not None:
        for _ in range(3):
            L = lufs_max(x, sr) if usul == "max" else lufs(x, sr)
            x = x*db(maqsad-L); x = cheklagich(x, chek, sr)
    else: x = x/np.max(np.abs(x))*db(chek)
    p = os.path.join(OUT, nom + ".ogg"); os.makedirs(os.path.dirname(p), exist_ok=True)
    ch = 2 if x.ndim == 2 else 1
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", str(ch), "-i", "-", "-c:a", "libvorbis", "-q:a", str(q), "-map_metadata", "-1"]
    for k, v in (tag or {}).items(): cmd += ["-metadata", f"{k}={v}"]
    subprocess.run(cmd + [p], input=x.astype(np.float32).tobytes(), check=True)
    return p

def rasm(fayllar, chiq, sr=SR, ustun=3, fmax=16000, sarlavha=None, h=2.2, w=5.2, nper=1024, davom=None):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    n = len(fayllar); q = (n+ustun-1)//ustun
    fig, ax = plt.subplots(q, ustun, figsize=(w*ustun, h*q), squeeze=False)
    for i, f in enumerate(fayllar):
        a = ax[i//ustun][i % ustun]; nom, x = f if isinstance(f, tuple) else (os.path.basename(f), oqi(f, sr))
        if x.ndim == 2: x = x.mean(1)
        if davom: x = x[:int(davom*sr)]
        np_ = min(nper, max(64, len(x)//4)); F, T, S = signal.spectrogram(x, sr, nperseg=np_, noverlap=np_*3//4)
        S = 10*np.log10(S+1e-14); a.pcolormesh(T, F, S, vmin=S.max()-80, vmax=S.max(), cmap="magma", shading="auto", rasterized=True)
        a.set_ylim(40, fmax); a.set_yscale("symlog", linthresh=1000); a.set_yticks([200, 500, 1000, 2000, 4000, 8000]); a.set_yticklabels(["200", "500", "1k", "2k", "4k", "8k"], fontsize=6); a.tick_params(axis="x", labelsize=6)
        a.set_title(nom, fontsize=8)
    for j in range(n, q*ustun): ax[j//ustun][j % ustun].axis("off")
    plt.tight_layout(); plt.savefig(chiq, dpi=70); plt.close()
