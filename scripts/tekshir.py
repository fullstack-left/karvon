"""Kodda ishlatilgan matn kalitlari va ovoz fayllari haqiqatan bormi? Ortiqcha kalitlar ham aytiladi."""
import glob
import json
import os
import re
import sys

ILDIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game")
kod = {f: open(f, encoding="utf-8").read() for f in glob.glob(os.path.join(ILDIZ, "src", "**", "*.gd"), recursive=True)}
hammasi = "\n".join(kod.values())
matn = json.load(open(os.path.join(ILDIZ, "data", "ui.json"), encoding="utf-8"))["uz"]
xato = []

for k in set(re.findall(r'Loc\.t\(\s*"([^"%]+)"\s*[,)]', hammasi)):
    if k not in matn and not k.endswith("."):
        xato.append(f"matn yo'q: {k}")
satrlar = set(re.findall(r'"([^"\n]*)"', hammasi))
for k in matn:
    boshi = k.rsplit(".", 1)[0] + "."
    if k not in satrlar and not any(s and (s == boshi or (("%" in s) and k.startswith(s.split("%")[0]) and "." in s)) for s in satrlar):
        xato.append(f"ishlatilmagan matn: {k}")

ovoz = os.path.join(ILDIZ, "assets", "ovoz")
for nom in set(re.findall(r'"((?:tovush|interfeys|muhit|musiqa)/[a-z_0-9%]+)"', hammasi)):
    fayl = nom.replace("%d", "1")
    if not any(os.path.exists(os.path.join(ovoz, fayl + q)) for q in (".ogg", "_1.ogg")):
        xato.append(f"ovoz yo'q: {nom}")
for nom, soni in re.findall(r'Sound\.any\("([a-z_/]+)", (\d)', hammasi) + re.findall(r'[^.]any\("([a-z_/]+)", (\d)', hammasi):
    if not os.path.exists(os.path.join(ovoz, f"{nom}_{soni}.ogg")):
        xato.append(f"ovoz yo'q: {nom}_{soni}")

for f, t in kod.items():
    if t.count("\n") > 460:
        xato.append(f"fayl juda uzun: {os.path.basename(f)} {t.count(chr(10))} qator")
print("\n".join("XATO: " + x for x in sorted(xato)) or "NATIJA: matn kalitlari va ovozlar joyida")
sys.exit(bool(xato))
