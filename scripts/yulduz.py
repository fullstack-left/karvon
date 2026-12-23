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
    json.dump({"named": nomli, "stars": yulduz, "dust": chang}, open(CHIQ, "w"), separators=(",", ":"))
    print(f"stars.json: {len(yulduz)} yulduz, {len(chang)} chang, {os.path.getsize(CHIQ) // 1024} KB; "
          f"Temirqoziq qutbdan {90 - math.degrees(math.asin(nomli['temirqoziq'][2])):.1f} gradus")


main()
