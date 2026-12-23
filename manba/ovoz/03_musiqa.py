"""Uch kuy: yol (talqin usuli 3/8+3/4, Sabo lad'i), tun (erkin o'lchov, Segoh lad'i), bozor (ufar 6/8, Rostga yaqin lad).
Kuylar shu loyiha uchun yozilgan. Cholg'u: haqiqiy torlar, kamon va charm yozuvlaridan sempler (qarang: HISOBOT.md)."""
from umumiy import *
import glob
rng = np.random.default_rng(1420)
REPO = DL+"/facebookincubator_Meta-open-sound/repo/systems/instruments/meta-nylon-guitar/ogg/"
FD = DL+"/sgossner_VCSL/repo/Membranophones/Struck Membranophones/"
ER = DL+"/sfzinstruments_aliexpress-erhu/repo/Samples/sus/"; CI = DL+"/sfzinstruments_cithara-barbarica/repo/Samples/nail/"
RC = DL+"/sgossner_VCSL/repo/Aerophones/Edge-blown Aerophones/Baroque Tenor Recorder/"
NT = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def midi(n):
    m = NT[n[0]]; k = 1
    while n[k] in "b#": m += 1 if n[k] == "#" else -1; k += 1
    return m+12*(int(n[k:])+1)
_k = {}
def ol(p):
    if p not in _k: x = oqi(p); i = np.argmax(np.abs(x) > .08*np.abs(x).max()); _k[p] = x[max(0, i-int(.002*SR)):]
    return _k[p]
def nrm(x): return x/(np.abs(x).max()+1e-12)
def aniq(x, nominal, a=.3, uz=.9):
    """Namunaning haqiqiy balandligi (midi, kasr bilan): nominal atrofida +-90 sentdan eng kuchli cho'qqi."""
    y = x[int(a*SR):int((a+uz)*SR)]; y = y if len(y) > 6000 else x[int(.05*SR):]; q = np.abs(np.fft.rfft(y*np.hanning(len(y)), 2**19)); f = np.fft.rfftfreq(2**19, 1/SR); best = []
    for h in (1, 2, 3):                                    # uch garmonika bo'yicha o'rtacha
        f1 = h*440*2**((nominal-69)/12); w = (f > f1*2**(-.9/12)) & (f < f1*2**(.9/12)); i = np.argmax(q*w); best.append((69+12*np.log2(f[i]/h/440), q[i]))
    m = np.array([b[0] for b in best]); w = np.array([b[1] for b in best])**.5; med = np.average(m, weights=w); return med

def teng(x, sek=.35):
    """Namunalarni bir xil kuchga keltiradi (zarbdan keyingi 0.35 s RMS), aks holda ba'zi pardalar sakrab chiqadi."""
    return x/rms(x[int(.004*SR):int(sek*SR)])*.12

class Pult:
    """Halqasimon mikser: sikl oxiridan oshgan jarang boshiga tushadi, shuning uchun ulanishda uzilish yo'q."""
    def __init__(s, sek): s.n = int(sek*SR); s.y = np.zeros((s.n, 2)); s.a = np.zeros((s.n, 2))
    def qoy(s, x, t, g=0, pan=0., aks_=.25):
        i = int(round(t*SR)) % s.n; L = db(g)*np.cos((pan+1)*np.pi/4); Rr = db(g)*np.sin((pan+1)*np.pi/4); k = 0
        while k < len(x):
            m = min(len(x)-k, s.n-i); seg = np.stack([x[k:k+m]*L, x[k:k+m]*Rr], 1); s.y[i:i+m] += seg; s.a[i:i+m] += aks_*seg; k += m; i = 0
    def qatlam(s, nom):
        y = s.y-getattr(s, 'o', 0); s.o = s.y.copy(); print(f'  {nom}: LUFS {lufs(y):.1f}, eng balandi {lufs_max(y):.1f}')
    def yakun(s, ir):
        F = np.fft.rfft(s.a, axis=0); H = np.fft.rfft(np.pad(ir, ((0, max(0, s.n-len(ir))), (0, 0)))[:s.n], axis=0); return s.y + np.fft.irfft(F*H, s.n, axis=0)

# ---------------------------------------------------------------- DUTOR
def tana_ir():
    """Dutor kosasi: yupqa tut taxtasi. Qisqa so'nuvchi rezonanslar (yog'och 'quti' ohangi)."""
    t = np.arange(int(.12*SR))/SR; h = np.zeros(len(t)); r = np.random.default_rng(5)
    for f, a, T in [(208, .5, .10), (296, 1.0, .09), (415, .95, .075), (548, .7, .06), (735, .75, .05), (980, .5, .042), (1370, .42, .034), (1880, .3, .026), (2600, .2, .02)]: h += a*np.sin(2*np.pi*f*t+r.uniform(0, 6.28))*10**(-3*t/T)
    return h/np.sqrt(np.sum(h**2))
TANA = tana_ir()
def tor(m, sim, kuch, yorug, uz, sirg=0., nola=0., cent=0.):
    """Bitta tor zarbi. sim: 'G' (kuy tori) yoki 'D' (jo'r tor). sirg: nechta yarim tondan sirg'alib kiradi; nola: tebranish (sent)."""
    past, yuq = (55, 73) if sim == "G" else (50, 68); s = int(np.clip(m, past, yuq)); nn = ["C", "Cs", "D", "Ds", "E", "F", "Fs", "G", "Gs", "A", "As", "B"][s % 12]+str(s//12-1)
    K_ = ("n", sim, nn)
    if K_ not in _k: _k[K_] = [teng(ol(REPO+f"INSGuitarNylon_String{sim}_{q}_{nn}_01.ogg")) for q in ("Vel01Finger", "Vel02Pick")]
    a, b = _k[K_]; n = min(len(a), len(b), int((uz+.6)*SR*1.3)); x = a[:n]*(1-yorug)+b[:n]*yorug
    k = int((uz+.05)*SR); t = np.arange(k)/SR; p = (m-s)+cent/100 - sirg*np.exp(-t/.028) + nola/100*np.sin(2*np.pi*5.2*t)*np.clip((t-.12)/.2, 0, 1)
    pos = np.concatenate([[0], np.cumsum(2**(p/12))[:-1]]); y = np.interp(pos, np.arange(n), x, right=0)
    T60 = 1.55*2**(-(m-55)/16); y = y*10**(-3*t/T60*.55)                       # ipak tor gitaradan tezroq so'nadi
    return fade(y*kuch, 0, min(.045, uz*.4))
KNOCK = fade(filtr(oqi(DL+"/f_isl/wood-knock.mp3", a=.655, b=.75), "band", [180, 2600]), .0005, .04); KNOCK = nrm(KNOCK)
SIYQ = nrm(filtr(np.random.default_rng(3).standard_normal(int(.02*SR)), "band", [1500, 6000])*np.exp(-np.arange(int(.02*SR))/(SR*.0035)))
def dutor(P, hodisa, g=0, pan=-.12, past=50):
    """hodisa: (vaqt, midi, zarb 'D'/'U', kuch, uzunlik, sirg, nola). Ikkala tor deyarli birga: 'D' pastdan yuqoriga, 'U' teskari."""
    qatl = np.zeros(P.n+SR*3); 
    for (t, m, z, v, uz, sirg, nola) in hodisa:
        t = max(0, t+rng.normal(0, .0045)); v *= rng.uniform(.88, 1.1); d = rng.uniform(.006, .013); ch = rng.normal(0, 2.5)
        yor = .22+.35*v if z == "D" else .45+.25*v; kuy = tor(m, "G", v, min(yor, .85), uz, sirg, nola, ch); jor = tor(past, "D", v*(.52 if z == "D" else .30), min(yor*.8, .7), uz*rng.uniform(.9, 1.0), 0, 0, 3)
        tk, tj = (t+d, t) if z == "D" else (t, t+d)
        for y, tt in ((kuy, tk), (jor, tj)): i = int(tt*SR); qatl[i:i+len(y)] += y[:len(qatl)-i]
        i = int(t*SR); qatl[i:i+len(SIYQ)] += SIYQ*v*.035
        if z == "D" and v > .75: qatl[i:i+len(KNOCK)] += KNOCK*v*.10*rng.uniform(.6, 1.2)      # kaftning qopqoqqa tegishi
    w = signal.fftconvolve(qatl, TANA)[:len(qatl)]; q = .58*filtr(qatl, "high", 170)+.42*w*rms(qatl)/rms(w)
    q = shelf(peak(peak(peak(q, 230, -4, 1.2), 900, 3, 1.0), 2400, 3.5, .8), 6500, -3); P.qoy(q, 0, g, pan, .30)

# ---------------------------------------------------------------- TANBUR (nohun bilan, metall tor)
CIS = [(midi(n), n) for n in ("E4", "Gb4", "Ab4", "B4", "Db5", "Eb5", "E5", "Gb5", "Ab5")]
def tanbur(P, hodisa, g=0, pan=.25, okt=0):
    for i, (t, m, v, uz, nola) in enumerate(hodisa):
        s, n = min(CIS, key=lambda q: abs(q[0]-m)); f = CI+f"cithara_{n.lower()}_nail_rr{rng.integers(1, 5)}.wav"; x = teng(ol(f))*2
        if ("c", f) not in _k: _k[("c", f)] = aniq(x, s, .08, .7)
        s = _k[("c", f)]
        k = int((uz+.05)*SR); tt = np.arange(k)/SR; p = m+okt-s + rng.normal(0, .02) + nola/100*(1-np.cos(2*np.pi*4.6*tt))*np.clip((tt-.10)/.15, 0, 1)*.5
        pos = np.concatenate([[0], np.cumsum(2**(p/12))[:-1]]); y = np.interp(pos, np.arange(len(x)), x, right=0)*10**(-3*tt/2.2*.5)
        y = shelf(peak(filtr(y, "high", 150), 700, 2.5), 4500, -5); P.qoy(fade(y*v, 0, .05), t+rng.normal(0, .006), g, pan, .35)

# ---------------------------------------------------------------- DOIRA
def _d(p, r, so, hp=None): x = tezlik(ol(FD+p), r)[:int(.9*SR)]; x = filtr(x, "high", hp) if hp else x; return nrm(x*np.exp(-np.arange(len(x))/(SR*so)))
BUM = [_d(f"Frame Drum/HDrumL_Hit_v3_rr{i}_Sum.wav", r, .16) for i, r in ((1, 1.28), (2, 1.30), (1, 1.31))]
BAK = [_d(f"Frame Drum/HDrumS_HitMuted_v3_rr{i}_Sum.wav", r, .07, 260) for i, r in ((1, 1.32), (2, 1.38), (1, 1.42))]
KA = [_d(p, r, .045, 320) for p, r in (("Frame Drum/HDrumS_HitMuted_v2_rr1_Sum.wav", 1.7), ("Darbuka/Darbuka_5_hit_vl1_rr1.wav", 1.25), ("Frame Drum/HDrumS_HitMuted_v2_rr2_Sum.wav", 1.6))]
HAL = [nrm(filtr(ol(DL+"/sgossner_VCSL/repo/Idiophones/Struck Idiophones/Tambourine 1/"+f), "high", 3200)[:int(.35*SR)]) for f in ("Tamb1_Hit_v1_rr1_Mid.wav", "Tamb1_Shake_rr1_Mid.wav", "Tamb1_Shake_rr2_Mid.wav")]
def doira(P, zarblar, g=0, pan=.12):
    for t, z, v in zarblar:
        t = max(0, t+rng.normal(0, .005)); v *= rng.uniform(.85, 1.12); q = {"B": BUM, "K": BAK, "k": KA}[z]; x = tezlik(q[rng.integers(len(q))], rng.uniform(.985, 1.015))
        w = {"B": 1.0, "K": .55, "k": .26}[z]; P.qoy(fade(x*v*w, 0, .05), t, g, pan, .22 if z == "B" else .3)
        h = HAL[rng.integers(3)]; h = h*np.exp(-np.arange(len(h))/(SR*.07)); P.qoy(h*v*{"B": .035, "K": .05, "k": .018}[z], t+.004, g, pan, .4)   # doira halqalari

# ---------------------------------------------------------------- G'IJJAK va NAY (uzluksiz ohang)
NM = ["c", "db", "d", "eb", "e", "f", "gb", "g", "ab", "a", "bb", "b"]
ERS = {}
for p in glob.glob(ER+"*_rr1.wav"):
    n = os.path.basename(p).split("_")[1]; ERS[12*(int(n[-1]))+NM.index(n[:-1])] = n      # fayl nomi bir oktava baland: d5 = haqiqiy D4 (293 Hz)
def _barqaror(x): e = np.sqrt(np.convolve(x**2, np.ones(4410)/4410, "same")); q = np.median(e[len(e)//4:len(e)//2]); return x/q
def chiziq(notalar, vib=18, vtez=5.6, glis=.075):
    """Bitta nafas/kamon: umumiy ohang egriligi (sirg'alish, tebranish, mayda og'ish) va kuch egriligi."""
    D = sum(d for _, d, *_ in notalar); n = int(D*SR); t = np.arange(n)/SR; p = np.zeros(n); vd = np.zeros(n); b = 0; che = []
    for i, (m, d, *o) in enumerate(notalar):
        a = int(b*SR); e = min(n, int((b+d)*SR)); p[a:e] = m; q = np.arange(e-a)/SR
        if d > .45: vd[a:e] = np.clip((q-.22)/.5, 0, 1)*np.clip((d-q)/.12, 0, 1)
        che.append((a, e, m)); b += d
    from scipy.ndimage import gaussian_filter1d
    p = gaussian_filter1d(p, glis*SR*.36, mode="nearest"); og = gaussian_filter1d(np.random.default_rng(int(rng.integers(1e9))).standard_normal(n//441+8), 14); og = np.interp(np.arange(n)/441, np.arange(len(og)), og/np.std(og))
    faz = 2*np.pi*np.cumsum(vtez*(1+.05*og))/SR; return p+vd*vib/100*np.sin(faz)+og*.045, che, n
def ijro(manba, notalar, kir=.09, chiq=.22, shakl=None, **kw):
    """manba(m, navbat) -> (namuna, asl_midi, boshlanish_s, barqaror_oxiri_s). Notalar orasida namunalar o'zaro erib o'tadi (legato)."""
    p, che, n = chiziq(notalar, **kw); y = np.zeros(n+SR); xf = int(.06*SR); nav = 0
    for i, (a, e, m) in enumerate(che):
        j = a
        while j < e:
            x, s, bo, ox = manba(m, nav); nav += 1; st = 0. if (i == 0 and j == a) else bo; r0 = 2**((m-s)/12); mx = int((ox-st)/r0*SR)-2*xf; k = min(e-j, max(mx, 4*xf)); u = min(k+xf, n+SR-j); idx = np.arange(max(0, j-xf), min(n, j+u)); 
            pos = st*SR + np.concatenate([[0], np.cumsum(2**((p[idx]-s)/12))[:-1]]); z = np.interp(pos, np.arange(len(x)), x, right=0); w = np.ones(len(z)); q = min(xf if j else int(.02*SR), len(w)//2); w[:q] = np.sin(np.linspace(0, np.pi/2, q)); w[-min(xf, len(w)//2):] *= np.cos(np.linspace(0, np.pi/2, min(xf, len(w)//2))); y[idx] += z*w; j += k
    y = y[:n]; t = np.arange(n)/n; g = shakl(t) if shakl else .72+.28*np.sin(np.pi*t)**.8; return fade(y*g, kir, chiq), p
def gij(m, nav):
    s = min(ERS, key=lambda q: abs(q-m-.01*(nav % 2))); f = ER+f"erhu_{ERS[s]}_sus_rr{nav%2+1}.wav"
    if ("g", f) not in _k: _k[("g", f)] = _barqaror(ol(f)); _k[("gm", f)] = aniq(_k[("g", f)], s)
    return _k[("g", f)], _k[("gm", f)], .42, min(2.0, len(_k[("g", f)])/SR-.35)
def gijjak(P, t, notalar, g=0, pan=.05, **kw):
    y, _ = ijro(gij, notalar, **kw); y = shelf(peak(peak(filtr(y, "high", 180), 480, 2, 1), 2300, 2, 1.2), 6500, -5); P.qoy(y*.1, t, g, pan, .42)
def _f0(x):
    y = x[int(.4*SR):int(.8*SR)]*np.hanning(int(.4*SR)); F = np.fft.rfft(y, 2**18); q = np.abs(F); f = np.fft.rfftfreq(2**18, 1/SR); i = np.nonzero(q > .25*q.max())[0][0]; return f[i+np.argmax(q[i:i+60])]
NAYS = {}
def _nay_yukla():
    for f in glob.glob(RC+"SusVib/*.wav"): x = _barqaror(ol(f)); NAYS[69+12*np.log2(_f0(x)/440)] = x
def nayn(m, nav): s = min(NAYS, key=lambda q: abs(q-m)); return NAYS[s], s, .35, min(2.2, len(NAYS[s])/SR-.4)
def nay(P, t, notalar, g=0, pan=-.2, **kw):
    if not NAYS: _nay_yukla()
    y, p = ijro(nayn, notalar, **kw); n = len(y); e = np.sqrt(np.convolve(y**2, np.ones(882)/882, "same")); r = np.random.default_rng(int(rng.integers(1e9)))
    f = 440*2**((np.median(p)-69)/12); ns = r.standard_normal(n); nf = filtr(ns, "band", [f*.92, f*1.1]); h = .5*nf/rms(nf)+.55*filtr(ns, "band", [1800, 7000])/rms(filtr(ns, "band", [1800, 7000]))   # dam (nafas) shovqini
    bosh_ = np.exp(-np.arange(n)/(SR*.05))*2.2+1; y = shelf(y, 2600, -7)+h*e*.055*bosh_; P.qoy(y*.1, t, g, pan, .55)

def kuy(matn):
    """'G3 2, A3 1 | ...' -> [(midi, uzunlik)]"""
    return [[(midi(q.split()[0]), float(q.split()[1])) for q in b.replace("/", ",").split(",")] for b in matn.strip().split("|")]
def zichla(y, ostona=-6., nisbat=2.0):
    """Halqasimon yumshoq kompressor: 120 ms o'rtacha kuch bo'yicha, telefon karnayida past joylar yo'qolmasin."""
    e = np.sqrt(np.fft.irfft(np.fft.rfft(np.mean(y**2, 1))*np.fft.rfft(np.pad(np.hanning(int(.24*SR))/np.hanning(int(.24*SR)).sum(), (0, len(y)-int(.24*SR)))), len(y)).clip(1e-12)); e = np.roll(e, -int(.12*SR)); L = 20*np.log10(e/np.sqrt(np.mean(e**2)))
    g = -np.clip(L-ostona, 0, None)*(1-1/nisbat); return y*db(g)[:, None]
def tugat(P, nom, ir, maqsad=-18.0, q=4):
    # sikl chetida filtr izi qolmasin: halqada 3 marta aylantirib o'rtasini olamiz
    z = np.tile(P.yakun(ir), (3, 1)); z = shelf(filtr(z, "high", 45), 9000, -1.5)[P.n:2*P.n]
    z = zichla(z); print(nom, "LUFS", round(lufs(z), 1)); saqla(z, "musiqa/"+nom, q=q, maqsad=maqsad, usul="int", chek=-2.0); return z

# ================================================================= 1. YO'L
def yol():
    u = .295; T = 9*u          # bitta doira davri 3/8+3/4 = 9 sakkizdan bir, ~2.66 s: tuyaning chayqalib yurishi
    K = kuy("""G3 2, A3 1/ B3 2, A3 2, G3 2| A3 2, B3 1/ C4 2, B3 1, A3 1, G3 2| G3 2, A3 1/ B3 2, C4 2, D4 2| C4 2, D4 1/ Bb3 2, A3 2, G3 2|
      G3 2, A3 1/ B3 2, C4 2, D4 2| E4 1, D4 1, C4 1/ D4 4, C4 2| Bb3 2, C4 1/ Bb3 1, A3 1, G3 2, A3 2| G3 3/ G3 6|
      D4 2, D4 1/ E4 2, D4 2, C4 2| D4 2, E4 1/ F4 2, E4 2, D4 2| D4 2, E4 1/ F4 2, G4 2, F4 2| E4 1, F4 1, E4 1/ D4 4, C4 2|
      D4 2, E4 1/ F4 2, E4 1, D4 1, C4 2| B3 2, C4 1/ D4 2, C4 2, Bb3 2| A3 2, Bb3 1/ C4 2, Bb3 2, A3 2| G3 3/ A3 2, B3 2, C4 2|
      D4 2, F4 1/ G4 4, F4 2| G4 2, A4 1/ G4 2, F4 2, E4 2| F4 2, G4 1/ A4 2, Bb4 2, A4 2| G4 1, A4 1, G4 1/ F4 2, E4 2, D4 2|
      G4 2, A4 1/ B4 2, C5 2, B4 2| A4 1, Bb4 1, A4 1/ G4 4, F4 2| Eb4 2, F4 1/ Eb4 2, D4 2, C4 2| D4 3/ D4 6|
      F4 2, E4 1/ D4 2, C4 2, B3 2| C4 2, D4 1/ E4 2, D4 2, C4 2| D4 2, Eb4 1/ D4 2, C4 2, Bb3 2| C4 2, Bb3 1/ A3 2, Bb3 2, C4 2|
      D4 1, C4 1, Bb3 1/ C4 2, Bb3 2, A3 2| Bb3 2, A3 1/ G3 2, A3 2, Bb3 2| A3 2, Bb3 1/ A3 2, G3 2, A3 2| G3 3/ G3 6""")
    P = Pult(len(K)*T); H = []; TB = []; Z = []
    for b, bar in enumerate(K):
        q = 0; bt = b*T; av = 16 <= b < 24
        for i, (m, d) in enumerate(bar):
            v = {0: 1.0, 3: .92}.get(int(q), .74)*(1.06 if av else 1); t = bt+q*u; sir = 2. if (d >= 2 and rng.random() < .22) else (1. if rng.random() < .15 else 0.)
            if d >= 4:      # uzun nota: dutorning takror zarblari
                nq = [("D", 0, v), ("U", 1.5, .42), ("D", 2, .62), ("U", 3, .45)]+([("D", 4, .6), ("U", 5, .4), ("U", 5.5, .32)] if d >= 6 else [])
            elif d == 3: nq = [("D", 0, v), ("U", 1, .42), ("D", 2, .58)]
            elif d == 2: nq = [("D", 0, v)]+([("U", 1, .40+.1*(q == 5))] if rng.random() < .82 else [])
            else: nq = [("D" if q % 2 == 0 else "U", 0, v*.86)]
            for k, (z, dq, vv) in enumerate(nq):
                nx = nq[k+1][1] if k+1 < len(nq) else d; H.append((t+dq*u, m, z, vv, max(.12, (nx-dq)*u*1.02+(.25 if k == len(nq)-1 and d >= 3 else 0)), sir if k == 0 else 0, 14 if d >= 3 else 6))
            if b >= 16 and (d >= 2 or q in (0, 3)): TB.append((t, m, .8*v, d*u+.35, 22 if d >= 2 else 0))
            q += d
        full = b >= 2
        Z += [(bt, "B", 1.0), (bt+2*u, "K", .8), (bt+3*u, "B", .72 if full else .5), (bt+5*u, "K", .85), (bt+7*u, "K" if b % 4 != 3 else "B", .7)]
        if b % 2: Z += [(bt+4*u, "k", .8), (bt+8*u, "k", .9)]
        if b % 4 == 3: Z += [(bt+(7.5+k*.25)*u, "k", .55+.12*k) for k in range(5)]
        if av: Z += [(bt+1*u, "k", .7), (bt+6*u, "k", .8)]
    dutor(P, H, 0); P.qatlam('dutor'); tanbur(P, TB, -21, .3); P.qatlam('tanbur'); doira(P, Z, -8.5); P.qatlam('doira')
    # g'ijjak: avj va furovardda kuyni soddaroq, ortidan ergashib aytadi (geterofoniya)
    for a, e, g in ((16, 20, -17), (20, 24, -15), (24, 28, -17), (28, 32, -19)):
        N = []
        for bar in K[a:e]:
            for m, d in bar:
                if N and (N[-1][0] == m or d < 2): N[-1] = (N[-1][0], N[-1][1]+d*u)
                else: N.append((m+12 if a >= 24 else m, d*u))
        N = [(m if m >= 62 else m+12, d) for m, d in N]; gijjak(P, a*T+.05, N, g, .22, kir=.25, chiq=.5)
    P.qatlam("g'ijjak"); return tugat(P, "yol", tovush_aks(rt=1.5, seed=31, yorqin=3600, stereo=True)*.75)

# ================================================================= 2. TUN
def tun():
    P = Pult(92.); d = lambda s: [(midi(q.split()[0]), float(q.split()[1])) for q in s.split(",")]
    # Daromad (past parda), miyonxat (o'rta), avj, furovard. Segoh: tayanch D, oltinchi pog'ona goh B, goh Bb.
    G = [(3.0, "D4 2.6, E4 .35, F4 1.5, E4 .4, D4 .35, E4 2.3"), (11.6, "D4 .4, E4 .35, F4 .8, G4 1.5, F4 .3, E4 .3, F4 .35, E4 .5, D4 3.0"),
         (20.6, "A4 1.9, G4 .35, A4 .3, B4 .9, A4 2.2, G4 .4, F4 .5, G4 2.2"), (30.6, "F4 .4, G4 .4, A4 1.5, B4 .35, C5 .9, B4 .4, A4 .4, G4 .5, F4 .4, E4 .5, F4 .4, G4 .4, A4 2.6"),
         (52.4, "D5 2.0, E5 .4, F5 1.6, E5 .35, D5 .4, C5 .5, D5 2.4"), (61.4, "F5 .8, E5 .35, D5 .35, E5 .5, D5 .35, C5 .4, D5 .4, C5 .4, Bb4 .5, A4 2.6"),
         (69.6, "C5 .5, Bb4 .4, A4 .4, Bb4 .7, A4 .35, G4 .4, F4 .5, G4 1.6, A4 .4, G4 .35, F4 .35, E4 1.9"), (79.4, "F4 .5, E4 .4, D4 .5, E4 .9, F4 .4, E4 .4, D4 4.6")]
    for i, (t, s) in enumerate(G): gijjak(P, t, d(s), 0 if i not in (4, 5) else 1, .06, vib=20, vtez=5.2+.15*(i % 3), glis=.10, kir=.16, chiq=.5)
    P.qatlam("g'ijjak")
    for t, s in [(41.8, "D5 2.4, C5 .4, B4 .5, C5 .4, A4 2.6"), (48.6, "A4 .5, C5 .5, D5 2.4"), (87.2, "A4 1.6, G4 .4, F4 .4, E4 .5, D4 2.2")]: nay(P, t, d(s), -3.5, -.28, vib=14, vtez=4.8, glis=.09, kir=.14, chiq=.45)
    P.qatlam('nay')
    # Jo'r ovoz: past kamon (g'ijjak yozuvining bir oktava pasti) D3 va A3, siklik
    for m, g, pan, sil in ((50, -13, -.15, 0.), (57, -18.5, .2, 3.1)):
        b = np.zeros(P.n+SR); 
        t = 0.
        while t < 92-.01:
            uz = 4.6; y, _ = ijro(lambda q, nav: (gij(q+12, nav)[0], gij(q+12, nav)[1], .42, 2.0), [(m, uz+1.0)], kir=1.0, chiq=1.0, vib=3, shakl=lambda s: np.ones_like(s)); y = filtr(y, "low", 1100, n=1); P.qoy(y*.1, t+sil, g+2.0*np.sin(2*np.pi*t/46), pan, .5); t += uz
    P.qatlam("jo'r kamon")
    # Tanbur ochiq torlari: siyrak, nafas orasida
    TB = []; t = .4
    while t < 91:
        for k, (m, v) in enumerate([(50, .9), (57, .6), (62, .5)] if rng.random() < .6 else [(50, .8), (62, .45)]): TB.append((t+k*rng.uniform(.20, .30), m, v, 3.2, 8))
        t += rng.uniform(3.4, 5.4)
    tanbur(P, [h for h in TB if h[0] < 91.5], -8.5, .32)
    P.qatlam('tanbur'); return tugat(P, "tun", tovush_aks(rt=2.4, seed=33, yorqin=3000, stereo=True, uzoq=.05)*1.0, -20.0)

# ================================================================= 3. BOZOR
def bozor():
    u = .158; T = 6*u; q = lambda s: kuy(s.replace(";", "|"))
    A = q("G3 2, A3 1, B3 2, C4 1; D4 3, D4 2, C4 1; B3 2, C4 1, D4 2, B3 1; C4 2, B3 1, A3 3; G3 2, A3 1, B3 2, C4 1; D4 2, E4 1, D4 2, C4 1; B3 2, A3 1, C4 1, B3 1, A3 1; G3 3, G3 3")
    B = q("D4 2, D4 1, E4 2, F4 1; G4 3, F4 2, E4 1; F4 2, E4 1, D4 2, E4 1; F4 2, E4 1, D4 3; E4 2, D4 1, C4 2, D4 1; E4 1, D4 1, C4 1, B3 2, C4 1; D4 2, C4 1, B3 1, C4 1, A3 1; G3 3, G3 3")
    C = q("G4 2, A4 1, G4 2, F4 1; G4 2, A4 1, B4 3; C5 2, B4 1, A4 2, G4 1; A4 2, G4 1, F4 3; F4 2, G4 1, A4 2, G4 1; F4 1, E4 1, D4 1, E4 2, F4 1; E4 2, D4 1, C4 1, D4 1, B3 1; C4 2, B3 1, A3 3")
    D = q("D4 1, C4 1, B3 1, C4 2, D4 1; B3 2, A3 1, B3 2, C4 1; C4 1, B3 1, A3 1, B3 2, C4 1; A3 2, G3 1, A3 3; B3 2, C4 1, D4 2, E4 1; D4 1, C4 1, B3 1, C4 1, B3 1, A3 1; B3 2, A3 1, G3 1, A3 1, B3 1; G3 3, G3 3")
    S = q("; ".join(["G3 6", "G3 6", "G3 6", "D4 3, C4 3"]*2)); shakl = [("S", S), ("A", A), ("A", A), ("B", B), ("B", B), ("C", C), ("C", C), ("D", D), ("A", A), ("B", B)]
    P = Pult(sum(len(k) for _, k in shakl)*T); H = []; TB = []; Z = []; b = 0; tr = 2   # +2 yarim ton: dutor balandroq sozlanadi
    for n_, (nom, K) in enumerate(shakl):
        for i, bar in enumerate(K):
            bt = b*T; at = {}; p = 0
            for m, d in bar: at[int(p)] = (m+tr, d); p += d
            cur = None; naq = [("D", 1.0), ("U", .42), ("D", .60), ("D", .88), ("U", .44), ("U", .55)] if nom != "S" else [("D", .8), None, ("U", .4), ("D", .7), ("U", .35), None]
            for s in range(6):
                if s in at: cur = at[s][0]
                if naq[s] is None: continue
                z, v = naq[s]; v = max(v, .66) if s in at else v*.85; H.append((bt+s*u, cur, z, v, u*1.05 if s != 5 else u*.95, 1. if (s in at and rng.random() < .12) else 0, 0))
            if i % 4 == 3 and nom != "S": H.append((bt+5.5*u, cur, "D", .5, u*.5, 0, 0))
            if nom in "CD" or n_ in (2, 4, 9):
                for s, (m, d) in at.items(): TB.append((bt+s*u, m, .95 if s in (0, 3) else .7, d*u+.12, 0))
            # ufar: bum . bak | bum bak-ka
            kuchli = 1 if nom != "S" else (.55+.06*i); Z += [(bt, "B", 1.*kuchli), (bt+2*u, "K", .75*kuchli), (bt+3*u, "B", .8*kuchli), (bt+4*u, "K", .9*kuchli)]; Z += [(bt+5*u, "k", .9)] if i % 2 else [(bt+1*u, "k", .6), (bt+5*u, "k", .8)]
            if i % 8 == 7: Z += [(bt+(4.5+k*.5)*u, "k", .8+.1*k) for k in range(3)]+[(bt+(3.25+k*.25)*u, "k", .5+.1*k) for k in range(3)]
            b += 1
    dutor(P, H, 0, -.15, past=52); P.qatlam('dutor'); tanbur(P, TB, -21, .3); P.qatlam('tanbur'); doira(P, Z, -10, .1); P.qatlam('doira')
    # nay: C qismida kuyni bir oktava yuqorida, qisqa nafaslar bilan
    b0 = sum(len(k) for _, k in shakl[:5])
    for rep in range(2):
        for a, e in ((0, 2), (2, 4), (4, 6), (6, 8)):
            N = [(m+tr+(12 if m < 62 else 0), d*u) for bar in C[a:e] for m, d in bar]; nay(P, (b0+8*rep+a)*T+.01, N, -11 if rep else -13, -.3, vib=8, vtez=5.5, glis=.03, kir=.03, chiq=.10)
    P.qatlam('nay'); return tugat(P, "bozor", tovush_aks(rt=.9, seed=35, yorqin=4200, stereo=True)*.7, -17.0)
if __name__ == "__main__":
    w = sys.argv[1:] or ["yol", "tun", "bozor"]
    for k in w: globals()[k]()
