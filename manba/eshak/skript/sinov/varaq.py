"""korinish.jpg: hamma kadr Godot'da (gl_compatibility). Avval YANGI=1 ./es.sh 1"""
import subprocess, os, shutil
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(os.path.dirname(os.path.dirname(D))); H = 'eshak:a=toqim+yugan'
ROWS = [
 [("Yonma-yon: ot+arava, eshak+arava_kichik, yukli eshak, tuya, odam", "guruh|ot:x=-2.2|arava:x=-2.2:y=2+3:o=dehqon:ko=otirish|%s+yuk_1:x=1.9:z=2.2|tuya:r=oddiy:a=hammasi:x=3.4:z=-1.6|odam:o=karvonboshi:ko=turish:x=.1:z=3.2|eshak:r=qongir:x=1.0:z=-1.2|arava_kichik:x=1.0:z=-1.2:y=1" % H)],
 [("Ot yurishda, qoplar, aravakash", "arava|ot:k=yurish:t=.3|arava:y=1:o=dehqon:ko=otirish:h=0:t=.07"), ("Soyabon, sandiq, gilamlar", "aravaorqa|ot:r=saman|arava:y=2+3:h=0")],
 [("Eshak va arava_kichik, yurish", "aravak|eshak:k=yurish:t=.6|arava_kichik:y=1:o=dehqon:ko=otirish:h=0:t=.1"), ("Ot yelishda, soyabonli arava", "aravayon|ot:r=qora:k=yelish:t=.4|arava:y=3:h=0:t=.04")],
 [("eshak_kulrang", "yon|eshak"), ("eshak_qongir", "uch|eshak:r=qongir"), ("Old", "old|eshak"), ("Orqa", "orqa|eshak:r=qongir"), ("Bosh", "bosh|eshak:r=qongir:a=yugan")],
 [("yuk_1", "min|%s+yuk_1" % H), ("yuk_2", "min|%s+yuk_2:r=qongir" % H), ("Chavandoz", "min|%s+jilov:o=dehqon:k=yurish:t=.2" % H), ("Xomut", "xomut|ot|arava:h=0")],
 [("yurish 0%", "yur|eshak:k=yurish:t=0"), ("25%", "yur|eshak:k=yurish:t=.25"), ("50%", "yur|eshak:k=yurish:t=.5"), ("yelish 0%", "yur|eshak:k=yelish:t=0:r=qongir"), ("25%", "yur|eshak:k=yelish:t=.25:r=qongir"), ("hurkish 27%", "yur|eshak:k=hurkish:t=.27")],
 [("turish: quloq", "uch|eshak:t=.53"), ("eshak_orta", "uch|eshak:n=orta"), ("eshak_uzoq", "uch|eshak:n=uzoq"), ("arava_uzoq + yuk_uzoq", "arava|ot|arava:n=uzoq:y=1")]]
subprocess.run([D + '/es.sh', '6'] + [k for r in ROWS for _, k in r], check=True, env=dict(os.environ, KENG='100'), stdout=subprocess.DEVNULL)
F = ImageFont.load_default(17); i = 0; out = []; W = 1600
for r in ROWS:
    im = [Image.open(f'/tmp/es/k_{i + k:02d}.png').convert('RGB') for k in range(len(r))]; i += len(r); h = min(int((W - 4 * (len(r) - 1)) / sum(x.width / x.height for x in im)), 800); row = Image.new('RGB', (W, h + 4), (30, 30, 30)); x0 = 0
    for (t, _), x in zip(r, im): x = x.resize((int(x.width / x.height * h), h), Image.LANCZOS); ImageDraw.Draw(x).text((8, 6), t, fill=(20, 20, 20), font=F); row.paste(x, (x0, 0)); x0 += x.width + 4
    out.append(row)
S = Image.new('RGB', (W, sum(r.height for r in out))); y = 0
for r in out: S.paste(r, (0, y)); y += r.height
S.save(A + '/eshak/korinish.jpg', quality=86); shutil.copy(A + '/eshak/korinish.jpg', A + '/arava/korinish.jpg'); print(S.size)
