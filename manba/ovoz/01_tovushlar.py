"""Bir martalik tovushlar: qo'ng'iroq, qadam, tuya, yuk, tanga, suv, qog'oz, muhr, eshik, qilich, tugmalar.
Hammasi haqiqiy yozuvlardan kesib, tozalab, qatlamlab yig'iladi. Manbalar: manbalar.json"""
from umumiy import *
rng = np.random.default_rng(1449)
O = DL+"/facebookincubator_Meta-open-sound/repo/corpora/oculus-audio-pack/ogg/"
I = DL+"/f_isl/"; L = DL+"/f_lav/"; M = DL+"/f_mutafail/"; G = DL+"/f_oga/"; W = DL+"/f_owl/"
V = DL+"/sgossner_VCSL/repo/Idiophones/Struck Idiophones/"
hovli = tovush_aks(rt=.45, seed=3, yorqin=4500)           # g'isht hovli
dala = tovush_aks(rt=.55, seed=5, yorqin=2600, n_early=5, uzoq=.05)   # ochiq sahro: siyrak, xira

def kes(p, a=None, b=None, hp=None, lp=None, r=None, kir=.003, chiq=.03):
    x = oqi(p, a=a, b=b)
    if hp: x = filtr(x, "high", hp)
    if lp: x = filtr(x, "low", lp)
    if r: x = tezlik(x, r)
    return fade(x, kir, min(chiq, len(x)/SR*.6))
def nrm(x): return x/np.max(np.abs(x))
def boshi(x, chek=-32, oldin=.003):
    """Boshidagi jimlikni kesadi (o'yinda kechikish bo'lmasin)."""
    m = np.abs(x); i = np.argmax(m > m.max()*db(chek)); return x[max(0, i-int(oldin*SR)):]
def oxiri(x, chek=-62, qoldiq=.02):
    e = np.sqrt(signal.lfilter(np.ones(220)/220, 1, x**2)); k = np.nonzero(e > e.max()*db(chek))[0]
    return x[:min(len(x), k[-1]+int(qoldiq*SR))]
def qosh(*lar, uz=None):
    """(signal, kechikish_s, kuch_dB) qatlamlarini qo'shadi."""
    n = max(len(x)+int(t*SR) for x, t, g in lar); y = np.zeros(n)
    for x, t, g in lar: i = int(t*SR); y[i:i+len(x)] += x*db(g)
    return y

# ---------------- QO'NG'IROQ ----------------
# Asos: Nepal qo'l qo'ng'iroqlari (VCSL, CC0) va tilli kichik qo'ng'iroq (fmiramar_, CC0).
# Yozuvni sekin aylantirish = shu qo'ng'iroqning xuddi o'zi, faqat kattaroq (chastota k marta past, jaranglash k marta uzun).
HB = [oqi(V+f"Hand Bells, Nepalese/HB_{i}.wav") for i in (1, 2, 3)]
CB = [oqi(V+f"Cowbells/{f}.wav") for f in ("Cowbell2_Normal_v3_rr1_Mid", "Cowbell1_Normal_v2_rr1_Mid", "Cowbell2_Normal_v2_rr1_Mid")]
FM = oqi(I+"camel-bell.mp3")
def choz(x, k, pol=-62):
    """Jaranglashni k marta uzaytiradi: so'nish egriligi yozuvning o'zidan olinadi, fon shovqiniga yetganda to'xtaydi."""
    x = nrm(boshi(x, -30)); n = 1764; e = np.sqrt(np.convolve(x**2, np.ones(n)/n, "same"))+1e-9; L = 20*np.log10(e/e.max()); m = (L > pol) & (np.arange(len(x)) > np.argmax(L)+.05*SR); end = np.nonzero(m)[0][-1]
    t = np.arange(len(x))/SR; A = np.polyfit(t[int(.08*SR):end], L[int(.08*SR):end], 1)[0]          # dB/s
    g = 10**((-A*(1-1/k))*np.minimum(t, end/SR)/20); y = x*g; return fade(y[:end], 0, .15*end/SR)
def qongiroq(asos, r, ichki, r3, temir, r2, til_db, temir_db, zarbalar, uzay, yorug=0, aks_db=-17, uz=4.5):
    b = nrm(tezlik(choz(filtr(asos, "high", 500), uzay), r)); ic = nrm(tezlik(choz(filtr(ichki, "high", 500), 1.0 if ichki is HB[2] else uzay*.8), r3))*(.55 if ichki is HB[2] else 1)
    ir = nrm(boshi(temir, -30)); ir = nrm(tezlik(ir, r2)); ir = ir*np.exp(-np.arange(len(ir))/(SR*.14))                      # temir (cho'ktirilgan) quruq jarangi
    til = nrm(boshi(asos, -30))[:int(.022*SR)]; til = filtr(til, "high", 1800)*np.exp(-np.arange(len(til))/(SR*.005))         # tilning temirga urilishi
    y = np.zeros(int(uz*SR))
    for i, (tt, kuch, tembr) in enumerate(zarbalar):
        rr = 1+rng.uniform(-.002, .002)
        k = qosh((shelf(tezlik(b, rr), 1500, tembr), 0, 0), (shelf(tezlik(ic, rr), 1500, tembr), .0015, -9), (ir, 0, temir_db), (til, 0, til_db+tembr*.5)); j = int(tt*SR); k = k[:len(y)-j]
        if i: y[j:] *= db(-2.5)      # til qaytib urilganda oldingi jarang biroz bo'g'iladi
        y[j:j+len(k)] += k*db(kuch)
    y = aks(shelf(y, 3000, yorug), dala, db(aks_db)); return fade(oxiri(boshi(y, -40, .001), -52, .05), .0005, .35)
Q = {
 "qongiroq_katta_1": qongiroq(HB[1], .50, HB[0], .66, CB[0], .80, -13, -8, [(0, 0, 0), (.235, -11, -4)], 2.3, -1),
 "qongiroq_katta_2": qongiroq(HB[0], .42, HB[1], .56, CB[0], .72, -14, -7, [(0, -1.5, -2), (.31, -6, 0)], 1.35, -2),
 "qongiroq_orta_1":  qongiroq(HB[1], .69, HB[2], .55, CB[1], .95, -14, -10, [(0, 0, 0), (.17, -13, -5)], 2.4, -1),
 "qongiroq_orta_2":  qongiroq(HB[0], .74, HB[1], .93, CB[2], 1.0, -15, -9, [(0, 0, -1), (.26, -7, -3), (.40, -17, -6)], 1.6, -2),
}
kich = boshi(filtr(FM[int(2.40*SR):int(3.95*SR)], "high", 500), -30); Q["qongiroq_kichik_1"] = fade(oxiri(aks(kich, dala, db(-20)), -56), .0005, .2)
for k, y in Q.items(): saqla(y, "tovush/"+k, q=5, maqsad=-17)
# Karvon: 9 tuya, har birining qo'ng'irog'i va qadami o'zicha (bir tekis emas), uzoqdan. Mono sikl, 24 s.
n = int(24*SR); kv = np.zeros(n)
nomlar = ["qongiroq_katta_1", "qongiroq_orta_1", "qongiroq_katta_2", "qongiroq_orta_2", "qongiroq_orta_1", "qongiroq_katta_1", "qongiroq_orta_2", "qongiroq_kichik_1", "qongiroq_orta_1"]
for i, nm in enumerate(nomlar):
    qadam_soni = 14+rng.integers(-2, 3); T = 24/qadam_soni; faz = rng.uniform(0, T); s = tezlik(nrm(Q[nm]), rng.uniform(.93, 1.07)); uzoqlik = i/8
    for k in range(qadam_soni):
        if rng.random() < .16: continue
        j = int((faz+k*T+rng.normal(0, .045))*SR); g = db(-3-13*uzoqlik+rng.normal(0, 2.2))*(.42 if k % 2 else 1)
        idx = (j+np.arange(len(s))) % n; np.add.at(kv, idx, s*g)
u = np.tile(kv, 2); u = u + db(-9)*signal.fftconvolve(u, tovush_aks(rt=1.1, seed=9, yorqin=1800, uzoq=.08))[:2*n]
kv = signal.sosfilt(signal.butter(1, 3800, "low", fs=SR, output="sos"), u)[n:]
saqla(kv, "muhit/karvon_qongiroqlari_sikl", q=4, maqsad=-24, usul="int")

# ---------------- QADAMLAR ----------------
zarb = boshi(kes(I+"sand-thud.mp3", .74, .95, hp=35, lp=420, r=.62, kir=.004, chiq=.12), -14, .006)         # og'ir narsa qumga tushishi: tuya og'irligi
fon = oqi(M+"footsteps_2.ogg", a=1.45, b=2.05)
def qum(a, b, r):
    x = oqi(M+"footsteps_2.ogg", a=a, b=b); x = shovqin_kamaytir(np.concatenate([fon, x]), fon, kuch=1.1, pol=.05)[len(fon):]
    return fade(tezlik(filtr(x, "high", 140), r), .012, .14)
QM = [(2.10, 2.62), (3.12, 3.90), (4.34, 5.00), (8.88, 9.50), (14.60, 15.40), (18.78, 19.55)]
for i, (a, b) in enumerate(QM):
    f = nrm(kes(G+f"fantozzi-sand-{'lr'[i%2]}{i//2+1}.m4a", hp=120, r=.62+.03*(i % 3), kir=.01, chiq=.15))
    x = qosh((nrm(qum(a, b, .74+.02*(i % 4))), .0, 0), (shelf(f, 2500, -5), .03, -7), (nrm(zarb), .025+.008*(i % 3), -5-(i % 3)))
    x = shelf(x, 4500, -5); saqla(fade(oxiri(boshi(x, -30, .008), -48), .006, .1), f"tovush/qadam_qum_{i+1}", q=4, maqsad=-25)
YR = ["ShoeDirtWalk_OS_01", "ShoeDirtWalk_OS_02", "ShoeDirtWalk_OS_03", "ShoeDirtWalk_OS_04", "ShoeDirtWalk_OS_05", "ShoeDirtRun_OS_02"]
for i, f in enumerate(YR):
    x = nrm(kes(O+f"FEETHmn_{f}.ogg", hp=60, r=.72+.025*(i % 3), kir=.004, chiq=.12)); x = shelf(shelf(x, 3000, -7), 300, 3, tur="low")
    x = qosh((x, 0, 0), (nrm(tezlik(zarb, 1.15+.05*(i % 3))), .006, -4)); saqla(fade(oxiri(boshi(x, -28, .004), -46), .003, .08), f"tovush/qadam_yer_{i+1}", q=4, maqsad=-24)
for i in range(6):
    x = nrm(kes(G+f"fantozzi-stone-{'lr'[i%2]}{i//2+1}.m4a", hp=70, r=.74+.03*(i % 3), kir=.002, chiq=.1)); x = shelf(x, 3500, -6)
    x = qosh((x, 0, 0), (nrm(tezlik(zarb, 1.5)), .004, -8)); x = aks(x, hovli, db(-20)); saqla(fade(oxiri(boshi(x, -28, .003), -46), .002, .08), f"tovush/qadam_gisht_{i+1}", q=4, maqsad=-24)

# ---------------- TUYA ----------------
c2 = oqi(M+"camels_2.ogg"); fon2 = c2[int(11.15*SR):int(12.3*SR)]; c2 = shovqin_kamaytir(c2, fon2, kuch=1.0, pol=.08)
c1 = oqi(M+"camels_1.ogg")
def tuya(x, a, b, r, kir=.03, chiq=.25):
    y = fade(filtr(x[int(a*SR):int(b*SR)], "high", 90), kir, chiq); y = tezlik(y, r); return aks(peak(y, 380, 2), dala, db(-22))
T = [tuya(c2, 14.55, 17.95, .92), tuya(c2, 1.62, 4.35, .95), tuya(c2, 21.28, 22.60, .90, .02, .2), tuya(c1, 13.05, 16.9, .94, .05, .9)]
for i, y in enumerate(T): saqla(fade(oxiri(boshi(y, -34, .02), -50), .01, .15), f"tovush/tuya_ovoz_{i+1}", q=4, maqsad=-19)

# ---------------- YUK, ARQON, QOP, TANGA ----------------
le = oqi(M+"leather_1.ogg"); lb = oqi(M+"leather_2.ogg"); lb = shovqin_kamaytir(lb, lb[int(5.5*SR):int(5.95*SR)], pol=.1)
for i, (f, a, b) in enumerate([("CLOTHMvmt_MovementWithGear_OS_01", 1.90, 3.0), ("CLOTHMvmt_MovementWithGear_OS_02", 9.70, 10.85), ("CLOTHMvmt_MovementWithGear_OS_03", 15.2, 16.3), ("CLOTHMvmt_MovementWithGear_OS_04", 11.25, 12.3)]):
    x = nrm(kes(O+f+".ogg", hp=80, r=.82, kir=.02, chiq=.2)); y = nrm(fade(tezlik(filtr(le[int(a*SR):int(b*SR)], "high", 110), .80), .05, .3))
    x = qosh((shelf(x, 5000, -5), 0, 0), (shelf(y, 3500, -6), .05, -7)); saqla(fade(oxiri(boshi(x, -30, .01), -44), .01, .15), f"tovush/yuk_gijir_{i+1}", q=4, maqsad=-24)
for i, (a, b) in enumerate([(.30, 2.05), (6.10, 7.60)]):   # taranglashgan charm/arqon
    x = fade(tezlik(filtr(lb[int(a*SR):int(b*SR)], "high", 130), .78+.1*i), .03, .3); saqla(fade(oxiri(boshi(shelf(x, 5000, -4), -26, .01), -40), .01, .2), f"tovush/arqon_{i+1}", q=4, maqsad=-24)
qp = [(I+"grain-pour.mp3", .3, 1.0), (I+"grain-pour.mp3", 2.0, 2.6)]
for i, (p, a, b) in enumerate(qp):
    don = fade(tezlik(filtr(oqi(p, a=a, b=b), "band", [250, 5000]), .7), .005, .5)*1; don *= np.exp(-np.arange(len(don))/(SR*.16)); mato = kes(I+"cloth.mp3", 0, .5, hp=80, lp=4500, r=.75, chiq=.2)
    gup = nrm(tezlik(zarb, .92-.1*i)); x = qosh((gup, .012, 0), (nrm(don), .02, -11), (nrm(mato), 0, -10)); saqla(fade(oxiri(boshi(x, -30, .004), -48), .003, .1), f"tovush/qop_{i+1}", q=4, maqsad=-20)
for i, (p, a, b, r) in enumerate([(I+"coins.mp3", 0, .62, .93), (L+"k_handleCoins.ogg", 0.03, .80, .9), (L+"rd_item_coins_01.ogg", None, None, .88), (L+"rd_item_coins_03.ogg", None, None, .86)]):
    x = kes(p, a, b, hp=250, r=r, kir=.001, chiq=.1); saqla(fade(oxiri(boshi(shelf(x, 7000, -4), -32), -46), .001, .08), f"tovush/tanga_{i+1}", q=5, maqsad=-22)

# ---------------- SUV ----------------
x = oqi(I+"water-pour.mp3", a=0, b=2.35); saqla(fade(boshi(filtr(x, "high", 150), -26), .02, .12), "tovush/suv_quyish", q=4, maqsad=-22)
x = oqi(W+"drink-sip-and-swallow.opus"); sip = fade(x[int(1.52*SR):int(2.36*SR)], .01, .1); yut = fade(x[int(.05*SR):int(.70*SR)], .01, .1)
x = qosh((nrm(sip), 0, 0), (nrm(yut), .78, -7), (nrm(tezlik(sip, .96)), 1.42, -2), (nrm(tezlik(yut, 1.05)), 2.2, -8)); saqla(boshi(filtr(x, "high", 110), -34), "tovush/suv_ichish", q=4, maqsad=-22)

# ---------------- QOG'OZ, MUHR, QALAM ----------------
for i, (f, a, b) in enumerate([("Page_Turn_1", .9, 1.75), ("Page_Turn_3", .35, 1.35), ("Page_Turn_2", .5, 1.68)]):
    x = oqi(L+f+".wav", a=a, b=b); x = fade(tezlik(filtr(x, "high", 130), .92), .03, .2); saqla(boshi(shelf(x, 6000, -2), -30, .01), f"tovush/varaq_{i+1}", q=4, maqsad=-23)
pw0 = oqi(L+"Pen_Writing_1.wav"); pw = shovqin_kamaytir(pw0[:int(1.85*SR)], pw0[int(.14*SR):int(.41*SR)], pol=.12, nper=1024)[int(.40*SR):]
saqla(fade(tezlik(filtr(pw, "high", 300), .85), .02, .15), "tovush/qalam", q=4, maqsad=-27)
yog = nrm(kes(I+"wood-knock.mp3", 5.55, 5.68, hp=60, r=.62, kir=.001, chiq=.06)); tap = nrm(kes(L+"Hardcover_Tap_1.wav", 0, .4, hp=45, r=.8, kir=.001, chiq=.15)); qg = nrm(kes(I+"paper.mp3", 0, .5, hp=400, r=.9, chiq=.3))
x = qosh((tap, .0, 0), (yog, .002, -4), (qg, .10, -20), (nrm(kes(I+"latch.mp3", .33, .5, hp=200, r=.7, chiq=.1)), .30, -19)); saqla(fade(oxiri(boshi(aks(x, hovli, db(-24)), -30, .002), -50), .001, .08), "tovush/tamga", q=5, maqsad=-18)

# ---------------- ESHIK ----------------
dk = oqi(I+"door-creak.mp3", a=.25, b=3.4); lt = nrm(kes(I+"latch.mp3", .3, .95, hp=60, r=.72)); gp = nrm(kes(O+"WOODImpt_LargeWoodDrop_OS_01.ogg", 0, .7, hp=45, r=.8, chiq=.3))
x = qosh((lt, 0, -4), (nrm(fade(tezlik(filtr(dk, "high", 90), .88), .08, .5)), .28, -3)); saqla(fade(oxiri(aks(boshi(x, -30), hovli, db(-19)), -48), .002, .2), "tovush/eshik_ochish", q=4, maqsad=-20)
x = qosh((nrm(fade(tezlik(filtr(dk[int(1.6*SR):int(2.7*SR)], "high", 90), .95), .1, .2)), 0, -8), (gp, 1.02, 0), (lt, 1.13, -8)); saqla(fade(oxiri(aks(x, hovli, db(-17)), -48), .02, .2), "tovush/eshik_yopish", q=4, maqsad=-19)

# ---------------- QILICH ----------------
x = oqi(M+"sworddraw_2.ogg", a=1.10, b=1.95)*.5; sk = nrm(kes(O+"WEAPSwrd_SwordScrape_OS_01.ogg", hp=200, r=.86, chiq=.4)); x = qosh((nrm(fade(filtr(tezlik(x, .88), "high", 220), .01, .25)), 0, 0), (shelf(sk, 6000, -4), .04, -9))
saqla(fade(oxiri(boshi(shelf(x, 6500, -4), -28, .004), -50), .003, .15), "tovush/qilich_sugurish", q=5, maqsad=-19)
b2 = oqi(M+"battle_2.ogg"); zar = [(O+"WEAPSwrd_SwordClash_OS_01.ogg", None, None, 1.97, 2.85), (O+"WEAPSwrd_Sword_OS_01.ogg", None, None, 4.63, 5.42), (G+"sword-clash-3.m4a", None, None, .03, .70)]
for i, (p, a, b, c, d) in enumerate(zar):
    k = nrm(boshi(kes(p, a, b, hp=150, r=.88, kir=.0005, chiq=.4), -24, .001)); e = nrm(boshi(fade(filtr(b2[int(c*SR):int(d*SR)], "high", 180), .0005, .3), -20, .001))
    x = qosh((k, 0, 0), (e, .004, -5), (nrm(tezlik(zarb, 2.0)), 0, -12)); x = shelf(x, 6000, -4); saqla(fade(oxiri(aks(x, dala, db(-21)), -52), .0005, .2), f"tovush/qilich_zarba_{i+1}", q=5, maqsad=-17)

# ---------------- TUGMALAR (yog'och, qog'oz, kigiz, charm, tanga, kichik qo'ng'iroq) ----------------
U = {
 "ui_yogoch": (kes(I+"wood-knock.mp3", 2.52, 2.66, hp=120, r=.92, kir=.0005, chiq=.07), -25),
 "ui_yogoch_orqaga": (kes(I+"wood-knock.mp3", 1.00, 1.14, hp=90, r=.70, kir=.0005, chiq=.08), -26),
 "ui_qogoz": (kes(L+"Page_Turn_Fast.wav", 3.05, 3.42, hp=250, r=1.0, kir=.004, chiq=.12), -27),
 "ui_kigiz": (shelf(qosh((nrm(kes(L+"Softcover_Tap_1.wav", 0, .3, hp=60, r=.72, kir=.001, chiq=.15)), 0, 0), (nrm(kes(I+"cloth.mp3", .05, .35, hp=120, lp=2500, r=.8, chiq=.15)), .01, -14)), 1500, -8), -24),
 "ui_charm": (kes(L+"k_handleSmallLeather.ogg", hp=90, r=.85, kir=.003, chiq=.08), -26),
 "ui_tanga": (qosh((nrm(kes(I+"coins.mp3", .36, .60, hp=500, r=.97, kir=.0005, chiq=.1)), 0, 0), (nrm(kes(I+"wood-knock.mp3", 2.52, 2.62, hp=150, r=.8, kir=.0005, chiq=.05)), 0, -12)), -25),
 "ui_qongiroq": (aks(fade(nrm(tezlik(boshi(filtr(HB[2], "high", 700), -30), .78))[:int(1.3*SR)], .0005, .7), hovli, db(-22)), -25),
 "ui_yozuv": (kes(L+"Fine_Felt_Writing_1.wav", .1, .55, hp=350, r=.9, kir=.01, chiq=.12), -29),
}
for k, (x, g) in U.items(): saqla(fade(oxiri(boshi(x, -30, .001), -50), .0005, .05), "interfeys/"+k, q=5, maqsad=g)
print("tayyor")
