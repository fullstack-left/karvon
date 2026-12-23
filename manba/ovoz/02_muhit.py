"""Muhit sikllari: shamol, bo'ron, tun, bozor, olov, daryo. Haqiqiy dala yozuvlari; ulanish teng quvvatli o'tish bilan."""
from umumiy import *
rng = np.random.default_rng(7)
M = DL+"/f_mutafail/"; I = DL+"/f_isl/"; A = DL+"/f_omarchy/"; T = DL+"/f_timefly/"
V = DL+"/sgossner_VCSL/repo/Idiophones/Struck Idiophones/"
R3 = 32000
def st(p, a, b, hp=None, lp=None): 
    x = oqi(p, SR, 2, a, b)
    if hp: x = filtr(x, "high", hp)
    if lp: x = filtr(x, "low", lp)
    return x
def keng(x, surish, n):
    """Mono yozuvdan tabiiy kenglik: chap va o'ng kanal bir yozuvning turli joyidan olinadi (siklik)."""
    m = len(x); i = np.arange(n); L = x[i % m]; Rr = x[(i+int(surish*SR)) % m]; return np.stack([.88*L+.35*Rr, .35*L+.88*Rr], 1)
def yoz(x, nom, maqsad, sek, q=3, sr=R3, chek=-1.5):
    x = sikl(x, sek); y = np.tile(x, (3, 1) if x.ndim == 2 else 3); y = signal.resample_poly(y, sr, SR, axis=0) if sr != SR else y
    n = int(round(len(x)*sr/SR)); y = y[n:2*n]             # resample chetlarda ham uzluksiz qolsin
    saqla(y, "muhit/"+nom, sr=sr, q=q, maqsad=maqsad, usul="int", chek=chek)

# Kunduzgi shamol: felix.blume, cho'l yerida (stereo), tinch bo'lagi
x = st(A+"wind.ogg", 44, 82, hp=45); x = shelf(x, 200, -5, tur="low")
e = np.sqrt(signal.sosfiltfilt(signal.butter(2, .25, "low", fs=SR, output="sos"), np.mean(x**2, 1)).clip(1e-9)); x = x*((e/np.median(e))**-.5)[:, None]      # katta zarbalarni yumshatish: kunduzgi shamol tinch
yoz(x, "shamol_kun_sikl", -30, 4)

# Bo'ron: shu yozuvning eng kuchli shamollari + uvillash (lextrack) + cho'l shamoli (craigsmith) + mayda qum uchishi (guruch donalari yozuvi, yuqori filtr)
n = int(40*SR); g = st(A+"wind.ogg", 198, 238, hp=35)[:n]
w2 = oqi(M+"wind_2.ogg"); w2 = sikl(filtr(w2, "band", [120, 6000]), 2.5); w1 = sikl(filtr(oqi(M+"wind_1.ogg", a=.5, b=21), "high", 60), 2.5)
gr = sikl(filtr(oqi(I+"grain-pour.mp3", a=.1, b=3.9), "high", 2600), .4)
qum = np.zeros((n, 2))
for c in range(2):                                          # donalarni tasodifiy bo'laklab yoyish: takror eshitilmaydi
    pos = 0
    while pos < n:
        L = int(rng.uniform(.25, .7)*SR); s = rng.integers(0, len(gr)-L); k = tezlik(gr[s:s+L], rng.uniform(.8, 1.25)); k = k*np.hanning(len(k)); e = min(n, pos+len(k)); qum[pos:e, c] += k[:e-pos]; pos += int(len(k)*.42)
env = np.sqrt(signal.sosfiltfilt(signal.butter(2, .5, "low", fs=SR, output="sos"), np.mean(g**2, 1)).clip(1e-8)); env = env/env.max()
v = g/rms(g) + .75*keng(w2, 7.3, n)/rms(w2) + .8*keng(w1, 8.1, n)/rms(w1)
v = v*(.55+.6*env[:, None]) + .30*(qum/rms(qum))*(.12+env[:, None]**1.5)
v = shelf(peak(v, 520, 2.0, .8), 4500, 3); yoz(v, "boron_sikl", -20, 5, chek=-2)

# Tun: chirildoqlar (felix.blume, yaqindan) + yengil shamol
c = st(A+"crickets.ogg", 85, 127, hp=250); c = shelf(c, 3500, -3); n = len(c)
w = st(A+"wind.ogg", 44, 86, hp=50, lp=900)[:n]; u = c/rms(c)*db(-3) + w/rms(w)*db(-2)*.8
yoz(u, "tun_sikl", -31, 4)

# Bozor: uch xil haqiqiy olomon (Mali qishloq bozori, Tunis madinasi, zal shovqini) ustma-ust: til ajralmaydi. Uzoqda misgar (sandon), eshak.
n = int(52*SR); d = sikl(oqi(T+"street_diafarabe.ogg", a=.3, b=29.6), 2); t = sikl(oqi(T+"street_tunis.ogg", a=.5, b=29.5), 2); z = st(I+"crowd-murmur.mp3", .5, 27.5); z = sikl(z, 2)
z = z[np.arange(n) % len(z)]; hv = tovush_aks(rt=.9, seed=21, yorqin=2600, stereo=True)
b = keng(d, 11.7, n)/rms(d) + .62*keng(t, 13.9, n)/rms(t) + .55*z/rms(z)
b = filtr(shelf(b, 3500, -4), "high", 110)
uz = np.zeros((n, 2)); an = [oqi(p) for p in sorted(__import__("glob").glob(V+"Anvil/*.wav"))[:6]]; print("sandon", len(an), [round(len(a)/SR, 1) for a in an])
for b0, soni, pan in [(3.2, 9, .75), (17.5, 7, .7), (34.0, 11, .8)]:       # misgar bolg'asi: qo'l maromi bilan, juda uzoqda
    tt = b0
    for k in range(soni):
        a = an[rng.integers(len(an))]; a = a[np.argmax(np.abs(a) > .1*np.abs(a).max()):][:int(.8*SR)]; a = a/np.abs(a).max()*np.exp(-np.arange(len(a))/(SR*.16)); a = tezlik(a, 1.18+rng.uniform(-.01, .01)); j = int(tt*SR); e = min(n, j+len(a)); gk = (.5+.5*(k % 3 == 0))*rng.uniform(.8, 1.1)
        uz[j:e, 0] += a[:e-j]*(1-pan)*gk; uz[j:e, 1] += a[:e-j]*pan*gk; tt += .43+rng.normal(0, .018)
an_ = uz.copy(); uz[:] = 0
es = filtr(oqi(I+"donkey.mp3", a=0, b=1.3), "band", [250, 3500]); es = fade(es, .02, .3)/np.abs(es).max(); j = int(26.3*SR); uz[j:j+len(es), 0] += .5*es; uz[j:j+len(es), 1] += .16*es
def uzoqdan(u, lp): u = filtr(u, "low", lp); u = .35*u + .8*np.stack([signal.fftconvolve(u[:, k], hv[:, k])[:n] for k in range(2)], 1); return u/np.abs(u).max()
b = b/rms(b)*.1 + uzoqdan(an_, 5500)*.24 + uzoqdan(uz, 3200)*.17
yoz(b, "bozor_sikl", -25, 3)

# Olov (mono, 3D): yirik chirsillash (jmehlferber) + o'choq gurillashi (Vrymaa)
f = filtr(oqi(M+"fire_3.ogg", a=.5, b=22.5), "high", 60); g = sikl(filtr(oqi(I+"fire-crackle.mp3", a=.15, b=5.6), "band", [60, 2500]), 1.0); n = len(f)
o = f/rms(f) + .55*g[np.arange(n) % len(g)]/rms(g); yoz(o, "olov_sikl", -24, 2, q=4, sr=SR)
# Daryo (mono, 3D): IceVFX
r = filtr(oqi(A+"stream.ogg", a=60, b=84), "high", 90); yoz(shelf(r, 5000, -3), "daryo_sikl", -25, 3, q=3)
print("tayyor")
