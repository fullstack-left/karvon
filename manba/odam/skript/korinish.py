"""korinish.png: hamma qahramon, yuzlar, minish va harakat kadrlari. Avval qahramonlar.py ishlagan bo'lsin."""
import os
import subprocess
import sys

BU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/tmp/odam_py")
from PIL import Image, ImageDraw, ImageFont

S, T = "/tmp/odam_ish/sinov/", "/tmp/odam_ish/"
ISM = ["karvonboshi", "savdogar", "qaroqchi", "qoriqchi", "ayol", "chol"]
KL = ["turish", "gaplashish", "turish", "tayoq_turish", "turish", "tayoq_turish"]


def rasm(nom, w, h, sc, cx, cz, q):
    subprocess.run([sys.executable, BU + "/rasm.py", T + nom, str(w), str(h), str(sc), str(cx), str(cz), *q], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return Image.open(T + nom).convert("RGB")


k = S + "karvonboshi.glb"
im = [
    ("Olti qahramon, old tomondan", rasm("s1.png", 1400, 640, 5.5, 2.25, 1.10, [f"{S}{n}.glb|{i * 0.9}|0|{c}|10" for i, (n, c) in enumerate(zip(ISM, KL))])),
    ("3/4 ko'rinish va orqadan (karvonboshi, ayol)", rasm("s2.png", 1400, 600, 5.9, 2.42, 1.08, [f"{S}{n}.glb|{i * 0.98}|{b}|{c}|10" for i, (n, c, b) in enumerate(zip(ISM, KL, (150, 40, 40, 40, 145, 40)))])),
    ("Yuzlar: karvonboshi, ayol (Zumrad), savdogar, chol", rasm("s3.png", 1400, 470, 1.75, 0.66, 1.60, [f"{k}|0|25||", f"{S}ayol.glb|0.44|-20||0|0|0.09", f"{S}savdogar.glb|0.88|20||", f"{S}chol.glb|1.32|-20||0|0|0.03"])),
    ("Minish (egar o'rindig'i = Root) va o'tirish", rasm("s4.png", 1400, 520, 5.9, 2.33, 0.62, [f"{k}|0|0|minish_yurish|10|0|0.55", f"{k}|0.95|70|minish_yurish|35|0|0.55", f"{S}ayol.glb|1.9|30|minish_turish|10|0|0.55", f"{S}savdogar.glb|2.8|30|minish_yurish|20|0|0.55", f"{k}|3.7|25|otirish|40", f"{S}savdogar.glb|4.7|30|otirish|60"])),
    ("yurish, yurish, yugurish, sotish, salom, hujum, himoya, yiqilish", rasm("s5.png", 1400, 480, 7.3, 3.0, 0.95, [f"{k}|0|60|yurish|0", f"{k}|0.8|60|yurish|10", f"{k}|1.65|60|yugurish|8", f"{S}savdogar.glb|2.5|20|sotish|60", f"{k}|3.25|15|salom|36", f"{S}qaroqchi.glb|4.1|20|hujum|24", f"{S}qoriqchi_2.glb|5.0|20|himoya|15", f"{S}qaroqchi_2.glb|5.7|70|yiqilish|70"])),
]
f = ImageFont.load_default(20)
H = sum(x.height + 34 for _, x in im)
o = Image.new("RGB", (1400, H), "#2b241d")
d, y = ImageDraw.Draw(o), 0
for m, x in im:
    d.text((14, y + 5), m, fill="#e8d9bd", font=f)
    o.paste(x, (0, y + 34))
    y += x.height + 34
o.save(os.path.dirname(BU) + "/korinish.png", optimize=True)
