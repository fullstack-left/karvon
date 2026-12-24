"""Uch rasmdan (hammasi, old, fon) hamma ikonka: python3 yig.py [chiqish papkasi]"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
O = sys.argv[1] if len(sys.argv) > 1 else 'tayyor'; os.makedirs(O, exist_ok=True)

def jilo(im, sat=1.14, kon=1.06):
    """Rangi to'yinadi, yulduzlar atrofida nur."""
    im = im.convert('RGBA'); a = im.getchannel('A'); x = np.asarray(im.convert('RGB')).astype(np.float32)/255
    m = np.clip((x.min(2)-.70)/.2, 0, 1)*(x[..., 0] > .97)*(x[..., 2] < .86) # faqat yonib turgan yulduzlar
    g = Image.fromarray((m*255).astype('uint8')); n = im.width
    nur = sum(np.asarray(g.filter(ImageFilter.GaussianBlur(n*r))).astype(np.float32)/255*w for r, w in ((.006, .5), (.018, .9)))
    gr = x.mean(2, keepdims=True); x = gr+(x-gr)*sat; x = (x-.5)*kon+.5+.012
    x = 1-(1-np.clip(x, 0, 1))*(1-np.clip(nur, 0, 1)[..., None]*np.array([1, .80, .38]))
    r = Image.fromarray((np.clip(x, 0, 1)*255).astype('uint8')).convert('RGBA'); r.putalpha(a); return r

def kichik(im, n):
    r = im.resize((n, n), Image.LANCZOS)
    return r.filter(ImageFilter.UnsharpMask(.6, 60, 0)) if n <= 64 else r

def burchak(im, ulush=.215, hoshiya=.018):
    """Yumaloq burchak va zarhal hoshiya; tashqarisi shaffof."""
    n = im.width; S = 4*n
    def niqob(ich):
        m = Image.new('L', (S, S), 0); d = ich*S
        ImageDraw.Draw(m).rounded_rectangle((d, d, S-1-d, S-1-d), (ulush-ich)*S, fill=255); return m.resize((n, n), Image.LANCZOS)
    y = np.linspace(0, 1, n)[:, None]; x = np.linspace(0, 1, n)[None]; t = np.clip(1-(x+y)/2, 0, 1)[..., None]
    zar = np.array([150, 92, 18])*(1-t)+np.array([255, 224, 138])*t
    r = Image.fromarray(np.broadcast_to(zar, (n, n, 3)).astype('uint8')).convert('RGBA')
    r.paste(im.convert('RGB'), (0, 0), niqob(.012+hoshiya)); r.putalpha(niqob(.012)); return r

h, o, f = [jilo(Image.open(p+'.png')) for p in ('hammasi', 'old', 'fon')]
h.convert('RGB').save(f'{O}/karvon-1024.png'); h.convert('RGB').resize((512, 512), Image.LANCZOS).save(f'{O}/dokon-512.png')
n = h.width; q = int(n*.045); yaqin = h.crop((q, q, n-q, n-q)).resize((n, n), Image.LANCZOS) # kichik o'lchamda tuya kattaroq
katta = burchak(h); kich = burchak(yaqin, .2, .0)
kichik(katta, 256).save(f'{O}/ikonka-256.png'); kichik(katta, 192).save(f'{O}/ikonka-192.png')
r = [kichik(kich if z <= 40 else katta, z) for z in (256, 128, 64, 48, 40, 32, 24, 20, 16)]
r[0].save(f'{O}/karvon.ico', sizes=[i.size for i in r], append_images=r[1:])
# Android: ikki qavat. Old qavatga yumshoq soya, chunki fon alohida siljiydi
s = Image.new('RGBA', o.size, (6, 30, 48, 0)); al = o.getchannel('A').filter(ImageFilter.GaussianBlur(n*.011)).point(lambda v: int(v*.55))
s.putalpha(al); b = Image.new('RGBA', o.size, (6, 30, 48, 0)); b.alpha_composite(s, (int(n*.004), int(n*.010))); b.alpha_composite(o)
b.resize((432, 432), Image.LANCZOS).save(f'{O}/android-foreground-432.png'); f.convert('RGB').resize((432, 432), Image.LANCZOS).save(f'{O}/android-background-432.png')
# ko'rish varag'i
W = Image.new('RGB', (1500, 780), '#8c9aa8'); W.paste(katta.resize((512, 512), Image.LANCZOS), (20, 20), katta.resize((512, 512), Image.LANCZOS))
c = Image.open(f'{O}/android-background-432.png').convert('RGBA'); c.alpha_composite(Image.open(f'{O}/android-foreground-432.png'))
for i, (k, e) in enumerate((('d', 72), ('k', 72), ('s', 72))):
    m = Image.new('L', (1728, 1728), 0); d = ImageDraw.Draw(m); B = (e*4, e*4, 1728-e*4, 1728-e*4)
    d.ellipse(B, fill=255) if k == 'd' else d.rounded_rectangle(B, 280 if k == 'k' else 520, fill=255)
    m = m.resize((432, 432), Image.LANCZOS); W.paste(c, (500+i*310, -40), m)
x = 560
for im in r[1:]: W.paste(im, (x, 360), im); x += im.width+22
D = Image.new('RGB', (900, 180), '#1b1d22'); x = 20
for im in r[1:]: D.paste(im, (x, 20), im); x += im.width+22
W.paste(D, (560, 560)); x = 30
for z in (96, 72, 48): m = kichik(katta, z); W.paste(m, (x, 600), m); x += z+20
W.save(f'{O}/varaq.png')
