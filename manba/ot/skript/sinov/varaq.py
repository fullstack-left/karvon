from PIL import Image, ImageDraw, ImageFont
import glob, os
D = '/tmp/ot_sinov/v/'; W = 2400; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'korinish.png')
fp = [f for f in glob.glob('/usr/share/fonts/**/*.ttf', recursive=True) if 'DejaVuSans-Bold.' in f or 'LiberationSans-Bold.' in f] or glob.glob('/usr/share/fonts/**/*.ttf', recursive=True)
F = lambda s: ImageFont.truetype(fp[0], s) if fp else ImageFont.load_default(s)
a = lambda i: f'a_{i:02d}'
rows = [(560, [(a(0), "Karvonboshi, boyroq anjom, yurish"), (a(1), "Qaroqchi, oddiy anjom, chopish"), (a(2), "Oq ot, egar yaqindan")]),
 (470, [('b_00', "Tuya bilan yonma-yon (3/4)"), ('b_01', "Tuya bilan yondan: o'lcham mosligi")]),
 (430, [(a(3), '3/4'), (a(4), 'Yon'), (a(5), 'Old'), (a(6), 'Orqa'), (a(7), 'Bosh')]),
 (430, [(a(8), 'ot_jiyron'), (a(9), 'ot_qora'), (a(10), 'ot_oq'), (a(11), 'ot_saman')]),
 (400, [(a(12), 'Oddiy anjom'), (a(13), 'Boyroq anjom'), (a(14), 'Yugan'), (a(15), 'Qaroqchi, yon'), (a(16), 'Old'), (a(17), "Oyoq uzangida")]),
 (300, [(a(18 + i), f'yurish {p}') for i, p in enumerate(('0%', '12%', '25%', '37%'))] + [(a(22 + i), f'yelish {p}') for i, p in enumerate(('0%', '12%', '25%', '40%'))]),
 (330, [(a(26 + i), f'chopish {p}') for i, p in enumerate(('0%', '13%', '27%', '40%', '60%', '80%'))]),
 (330, [(a(32), 'hurkish 13%'), (a(33), 'hurkish 27%'), (a(34), 'hurkish 45%'), (a(35), 'turish'), (a(36), "turish: oyoq bo'sh"), (a(37), "turish: boshini burgan")]),
 (430, [(a(38), "ot_orta (1 784)"), (a(39), "ot_uzoq (414)"), (a(40), "O'yin kamerasiga yaqin"), (a(41), "Bahrom, saman ot")])]
out = []
for h, it in rows:
    ims = [Image.open(f'{D}{n}.png').convert('RGB') for n, _ in it]; ims = [i.crop((60, 0, 760, 720)) if i.width == 820 and h < 420 else i for i in ims]; ims = [i.crop((0, 60, i.width, 640)) if h == 560 else i for i in ims]
    tot = sum(i.width / i.height for i in ims); g = 6 * (len(ims) - 1); h2 = int((W - g) / tot); ws = [i.width / i.height * h2 for i in ims]; k = (W - g) / sum(ws); r = Image.new('RGB', (W, h2), 'white'); x = 0
    for i, w, (n, t) in zip(ims, ws, it):
        w2 = int(w * k); s = max(w2 / i.width, h2 / i.height); j = i.resize((int(i.width * s) + 1, int(i.height * s) + 1), Image.LANCZOS); a0 = (j.width - w2) // 2; b = int((j.height - h2) * .5); j = j.crop((a0, b, a0 + w2, b + h2)); ImageDraw.Draw(j).text((12, 8), t, font=F(22), fill=(40, 28, 18)); r.paste(j, (int(x), 0)); x += w2 + 6
    out.append(r)
c = Image.new('RGB', (W, sum(r.height + 6 for r in out)), 'white'); y = 0
for r in out: c.paste(r, (0, y)); y += r.height + 6
c.save(OUT, optimize=True); print(c.size, os.path.getsize(OUT) // 1024, 'KB')
