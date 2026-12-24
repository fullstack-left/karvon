#!/usr/bin/env python3
"""Realistik belgilarni o'yinga ko'chiradi: python3 scripts/rasm.py /yo'l/belgi
Manbasi manba/belgi (Blender). O'yinda 192x192, chetiga hoshiya qoldirilmaydi."""
import glob, os, sys
from PIL import Image

UNUSED = ("varaq", "paxta", "parvarish", "qilich", "qol", "soat", "tanga", "tezlik", "xavf", "yem", "yuk", "karvonboshi")  # hali oynada yo'q
there = os.path.join(os.path.dirname(__file__), "../game/assets/ui/rasm")
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.png"))):
    name = os.path.basename(f)
    if name[:-4] in UNUSED:
        continue
    im = Image.open(f).convert("RGBA")
    box = im.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox()
    side = max(box[2] - box[0], box[3] - box[1]) + 6
    mid = ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)
    out = Image.new("RGBA", (side, side))
    out.paste(im, (round(side / 2 - mid[0]), round(side / 2 - mid[1])))
    out.resize((192, 192), Image.LANCZOS).save(os.path.join(there, name))
