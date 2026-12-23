"""Haqiqiy osmon: game/data/stars.json. Manba: Yale Bright Star Catalog 5 (ochiq ma'lumot).

  python3 scripts/yulduz.py bsc5-short.json
  (fayl: github.com/brettonw/YaleBrightStarCatalog, MIT)

Yulduzlar 1449-yilga suriladi: yer o'qi aylangani uchun Temirqoziq u paytda qutbdan 4 gradusga yaqin
uzoqda edi. Somon yo'li uchun galaktika tekisligi atrofiga xira nuqtalar sochiladi.
Har yulduz: [x, y, z, yorqinlik, harorat]; z shimoliy qutb.
"""
import json
import math
import os
import random
import sys

YIL = 1449.5
CHEGARA = 4.9  # shundan xira yulduzlar olinmaydi
CHIQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game", "data", "stars.json")
NOMLI = {5191: "benetnash", 5054: "mizar", 4905: "aliot", 4660: "megrez", 4554: "fekda", 4295: "merak",
         4301: "dubhe", 424: "temirqoziq"}


# Logodagi tuya: yulduzlar ichida turgan shakl, birligi osmondagi gradus (manbasi: brend/yulduz_tuya.py)
TUYA_YULDUZ = {"dubhe": (-11.6, -1.1), "merak": (-10.6, 4.3), "fekda": (-2.6, 4.5), "megrez": (-1.3, 0.1),
               "aliot": (3.8, -1.8), "mizar": (7.8, -3.8), "benetnash": (14.6, -2.3)}
TANA = [(-16.5, 0.6), (-16.3, 4.0, -14.4, 8.3, -11.2, 8.3), (-9.2, 8.3, -7.9, 5.4, -6.9, 2.3),
        (-6.0, 5.4, -4.7, 9.1, -2.3, 9.1), (0.0, 9.1, 0.6, 4.9, 2.1, 2.5), (3.7, 0.5, 6.0, -1.0, 8.2, -1.2),
        (9.9, -1.35, 11.3, -0.5, 12.3, 1.4), (13.3, -5.9), (12.0, -7.7, 10.2, -8.5, 8.2, -8.6), (7.5, -10.6),
        (6.2, -8.6), (5.2, -10.2), (4.3, -8.0), (4.7, -11.4), (5.9, -16.2), (2.5, -16.2), (1.7, -11.6),
        (-0.5, -8.4), (-2.0, -11.6), (-2.3, -16.2), (-5.6, -16.2), (-4.9, -11.4), (-5.8, -6.4),
        (-7.2, -5.5, -8.8, -5.3, -10.2, -5.6), (-9.1, -10.6), (-10.0, -16.2), (-13.3, -16.2), (-12.6, -10.8),
        (-13.9, -8.4), (-15.6, -11.3), (-16.6, -16.2), (-19.8, -16.2), (-18.6, -10.9), (-17.2, -6.2),
        (-17.3, -2.9), (-19.6, -6.6), (-19.5, -3.8, -18.2, -0.4, -16.5, 0.6)]
BOSH = [(13.0, 1.9), (13.5, 3.6, 14.2, 5.0, 15.2, 5.9), (14.9, 8.0), (16.9, 6.6), (18.1, 6.5), (22.9, 3.6),
        (24.0, 2.8, 24.1, 1.5, 23.4, 0.5), (21.9, 0.9), (21.2, -0.2), (19.8, 0.1, 18.6, 0.0, 17.9, -1.4),
        (17.5, -3.6, 16.4, -5.4, 14.1, -6.6), (13.0, 1.9)]


def son(matn):
    return [float(q) for q in "".join(b if b in "0123456789." else " " for b in matn).split()]


def yonal(ra, dec):
    return [math.cos(dec) * math.cos(ra), math.cos(dec) * math.sin(ra), math.sin(dec)]


def surish(yil):
    """J2000 dan berilgan yilga presessiya matritsasi (IAU 1976)."""
    t = (yil - 2000) / 100
    s = math.radians(1 / 3600)
    zeta = (2306.2181 * t + 0.30188 * t * t + 0.017998 * t ** 3) * s
    z = (2306.2181 * t + 1.09468 * t * t + 0.018203 * t ** 3) * s
    q = (2004.3109 * t - 0.42665 * t * t - 0.041833 * t ** 3) * s
    a, b, c, d, e, f = math.cos(zeta), math.sin(zeta), math.cos(z), math.sin(z), math.cos(q), math.sin(q)
    return [[a * e * c - b * d, -b * e * c - a * d, -f * c], [a * e * d + b * c, -b * e * d + a * c, -f * d],
            [a * f, -b * f, e]]


def nuqtalar(yol, oraliq=0.42):
    """Shakl chizig'i bo'ylab teng oraliqdagi nuqtalar."""
    chiziq, oldin = [yol[0]], yol[0]
    for b in yol[1:]:
        if len(b) == 2:
            chiziq += [tuple(p + (q - p) * i / 12 for p, q in zip(oldin, b)) for i in range(1, 13)]
        else:
            a, c, d, e = oldin, b[0:2], b[2:4], b[4:6]
            for i in range(1, 25):
                t = i / 24
                chiziq.append(tuple((1 - t) ** 3 * a[k] + 3 * (1 - t) ** 2 * t * c[k] + 3 * (1 - t) * t * t * d[k]
                                    + t ** 3 * e[k] for k in (0, 1)))
        oldin = b[-2:]
    out, yurdi = [chiziq[0]], 0.0
    for p, q in zip(chiziq, chiziq[1:]):
        yurdi += math.dist(p, q)
        if yurdi >= oraliq:
            out.append(q)
            yurdi = 0.0
    return out


def tuya(nomli):
    """Tekislikdagi shaklni osmonga burab qo'yadi: yetti yulduz o'z o'rniga tushadi."""
    import numpy as np
    q = lambda x, y: np.array([math.radians(x), math.radians(y), 1.0]) / math.hypot(math.radians(x), math.radians(y), 1)
    a = np.array([q(*TUYA_YULDUZ[n]) for n in TUYA_YULDUZ])
    b = np.array([nomli[n] for n in TUYA_YULDUZ])
    u, _, vt = np.linalg.svd(a.T @ b)
    r = u @ vt
    xato = max(math.degrees(math.acos(min(1, float((p @ r) @ n / np.linalg.norm(n))))) for p, n in zip(a, b))
    assert xato < 0.6, f"shakl yulduzlarga tushmadi: {xato:.2f} gradus"
    return [[round(float(v), 4) for v in q(*p) @ r] for p in nuqtalar(TANA) + nuqtalar(BOSH)]


def main():
    m = surish(YIL)
    ko = lambda v: [round(sum(p * q for p, q in zip(qator, v)), 4) for qator in m]
    yulduz, nomli = [], {}
    for y in json.load(open(sys.argv[1], encoding="utf-8")):
        if "RA" not in y or float(y.get("V", 9)) > CHEGARA:
            continue
        h, mi, s = son(y["RA"])
        g, dm, ds = son(y["Dec"])
        dec = math.radians(g + dm / 60 + ds / 3600) * (-1 if y["Dec"].startswith("-") else 1)
        v = ko(yonal(math.radians(15 * (h + mi / 60 + s / 3600)), dec))
        if v[2] < -0.80:  # 40-kenglikda hech qachon chiqmaydi
            continue
        yulduz.append(v + [float(y["V"]), int(y.get("K", 6500))])
        if int(y["HR"]) in NOMLI:
            nomli[NOMLI[int(y["HR"])]] = v
    assert len(nomli) == 8, nomli.keys()

    r = random.Random(1449)
    qutb, markaz = yonal(math.radians(192.859), math.radians(27.128)), yonal(math.radians(266.405), math.radians(-28.936))
    yon = [qutb[1] * markaz[2] - qutb[2] * markaz[1], qutb[2] * markaz[0] - qutb[0] * markaz[2],
           qutb[0] * markaz[1] - qutb[1] * markaz[0]]
    chang = []
    while len(chang) < 1500:
        l = r.uniform(-math.pi, math.pi)
        if r.random() > 0.35 + 0.65 * math.cos(l / 2) ** 4:  # markazga qarab zichroq
            continue
        b = r.gauss(0, 0.085)
        if abs(b) < 0.03 and abs(l) < 1.2 and r.random() < 0.6:  # qora yo'lak
            continue
        v = ko([math.cos(b) * (math.cos(l) * p + math.sin(l) * q) + math.sin(b) * n
                for p, q, n in zip(markaz, yon, qutb)])
        if v[2] > -0.80:
            chang.append(v + [round(r.uniform(5.2, 6.4), 1), 7000])
    json.dump({"named": nomli, "stars": yulduz, "dust": chang, "camel": tuya(nomli)}, open(CHIQ, "w"), separators=(",", ":"))
    print(f"stars.json: {len(yulduz)} yulduz, {len(chang)} chang, {os.path.getsize(CHIQ) // 1024} KB; "
          f"Temirqoziq qutbdan {90 - math.degrees(math.asin(nomli['temirqoziq'][2])):.1f} gradus")


main()
