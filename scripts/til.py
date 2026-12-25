#!/usr/bin/env python3
"""O'yin matnining tarjimalari to'liqmi: game/data/til/*.json ni o'zbekcha manba bilan solishtiradi.

  python3 -I scripts/til.py              tekshiradi
  python3 -I scripts/til.py --royxat     hamma o'zbekcha matn, tartib raqami va joyi bilan
  python3 -I scripts/til.py --kam ru     ru tilida yetishmagan matnlar

Manba har doim o'zbekcha: data/ui.json (kalit bilan) va boshqa JSON'lardagi gaplar (o'zbekchasi kalit).
Tarjimada {n|день|дня|дней} songa qarab so'z tanlaydi, {shahar:ga} esa "shakl" dagi shaklni oladi.
"""
import json
import os
import re
import sys

ILDIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game", "data")
KITOBLAR = ["world", "mulk", "taxta", "qala", "qaroqchi", "map", "news", "events", "story", "talk", "xarita"]
NOMLAR = {"name", "role", "a", "label", "nom", "text", "q", "title", "hint", "opens", "levels"}  # Loc.WORDS bilan bir xil
TILLAR = ["ru", "en"]
# Belgi soni: tarjima shundan uzun bo'lsa, oynaga sig'masligi mumkin
CHEK = {"label": 34, "hint": 78, "role": 32}


def kitob(nom):
    with open(os.path.join(ILDIZ, nom + ".json"), encoding="utf-8") as f:
        return json.load(f)


def matnlar():
    """{o'zbekcha: (joyi, kaliti)}, uchragan tartibda."""
    bor = {}

    def yur(o, kalit, joy):
        if isinstance(o, dict):
            for a, b in o.items():
                yur(b, a, joy + "." + a)
        elif isinstance(o, list):
            for b in o:
                yur(b, kalit, joy)
        elif isinstance(o, str) and o and (kalit in NOMLAR or " " in o):
            bor.setdefault(o, (joy, kalit))

    for nom in KITOBLAR:
        yur(kitob(nom), "", nom)
    return bor


def joylar(t):
    return sorted(set(re.findall(r"\{([^}|:]+)[^}]*\}", t)))


def tekshir():
    xato, ui, gap = [], kitob("ui")["uz"], matnlar()
    for til in TILLAR:
        with open(os.path.join(ILDIZ, "til", til + ".json"), encoding="utf-8") as f:
            t = json.load(f)
        for manba, tarjima, nima in [({k: v for k, v in ui.items()}, t["ui"], "ui"), ({k: k for k in gap}, t["gap"], "gap")]:
            xato += [f"{til}: tarjima yo'q: {k}" for k in manba if not tarjima.get(k)]
            xato += [f"{til}: ortiqcha: {k}" for k in tarjima if k not in manba]
            for k in manba:
                m = tarjima.get(k, "")
                if m and joylar(m) != joylar(manba[k]):
                    xato.append(f"{til}: o'rin to'ldiruvchi boshqacha: {k}: {joylar(manba[k])} / {joylar(m)}")
                if m and m != " ".join(m.split()) and nima == "gap":
                    xato.append(f"{til}: ortiqcha bo'shliq: {m}")
                if m and '"' in m and "http" not in m and "Pack" not in m:
                    xato.append(f"{til}: tik qo'shtirnoq: {m}")
                if nima == "gap" and len(m) > CHEK.get(gap[k][1], max(105, int(len(k) * 1.45))):
                    xato.append(f"{til}: {len(m)} belgi, juda uzun: {m}")
        shakllar = {s for m in list(t["ui"].values()) + list(t["gap"].values()) for s in re.findall(r"\{\w+:(\w+)\}", m)}
        for nom, s in t["shakl"].items():
            xato += [f"{til}: {nom}: noma'lum shakl {x}" for x in s if x not in shakllar]
    print("\n".join("XATO: " + x for x in xato[:60]) or f"NATIJA: {len(TILLAR)} tilga {len(ui) + len(gap)} ta matn to'liq tarjima qilingan")
    return bool(xato)


if __name__ == "__main__":
    if "--royxat" in sys.argv:
        for i, (m, (joy, _)) in enumerate(matnlar().items()):
            print(f"{i}\t{joy}\t{m}")
    elif "--kam" in sys.argv:
        with open(os.path.join(ILDIZ, "til", sys.argv[-1] + ".json"), encoding="utf-8") as f:
            t = json.load(f)
        for m, (joy, _) in matnlar().items():
            if not t["gap"].get(m):
                print(f"{joy}\t{m}")
        for k, m in kitob("ui")["uz"].items():
            if not t["ui"].get(k):
                print(f"ui:{k}\t{m}")
    else:
        sys.exit(tekshir())
