"""Katalog: har modelni alohida kadrda. python3 katalog.py out.png ustun nom[:burchak[:yaqin[:baland]]] ..."""
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw
out, ust = sys.argv[1], int(sys.argv[2])
W, H = 480, 400
items, shots = [], []
nom = []
for i, a in enumerate(sys.argv[3:]):
    q = a.split(":")
    n, b = q[0], float(q[1]) if len(q) > 1 and q[1] else 28
    k = float(q[2]) if len(q) > 2 and q[2] else 1.0
    bal = float(q[3]) if len(q) > 3 else 0.32
    r = json.load(open(f"/tmp/bino_sinov/r/{n}.json"))
    x, y, z = r["hajm"]
    X = i * 700.0
    items.append([n, X, 0, 0, 0])
    R = max(math.hypot(x, z) * 0.5, y * 0.62)
    d = R / math.tan(math.radians(20)) * 1.12 * k
    t = math.radians(b)
    shots.append(dict(out=f"/tmp/bino_sinov/k_{i}.png", w=W, h=H, fov=40, to=[X, y * 0.46, 0],
                      **{"from": [X + d * math.sin(t), max(1.5, y * 0.46 + d * bal), -d * math.cos(t)]}))
    nom.append(f'{n}  {r["uch"]}')
S = dict(sun=0.55, az=-38, fog=False, ground=False, items=items, shots=shots, mat=os.environ.get("MAT") == "1")
# har biri alohida: yer 800 m, shuning uchun narsalar yer ustida bo'lishi uchun yer kerak emas
json.dump(S, open("/tmp/bino_sinov/kat.json", "w"))
r = subprocess.run(["xvfb-run", "-a", "-s", "-screen 0 1280x720x24", "/home/claude/godot/Godot_v4.7.2-stable_linux.x86_64", "--path", "/tmp/bino_sinov/g",
                "--rendering-driver", "opengl3", "--rendering-method", "gl_compatibility", "--audio-driver", "Dummy", "-s", "k.gd", "--", "/tmp/bino_sinov/kat.json"], capture_output=True, text=True, timeout=230)
for l in (r.stdout + r.stderr).splitlines():
    if any(z in l for z in ("leaked", "never freed", "PagedAlloc")): continue
    if "ERROR" in l or "vc=" in l or "rror" in l: print(l)
n = len(nom)
sat = (n + ust - 1) // ust
im = Image.new("RGB", (W * ust, H * sat))
d = ImageDraw.Draw(im)
for i in range(n):
    im.paste(Image.open(f"/tmp/bino_sinov/k_{i}.png").convert("RGB").resize((W, H)), (i % ust * W, i // ust * H))
    d.text((i % ust * W + 8, i // ust * H + 6), nom[i], fill=(20, 20, 20))
im.save(out)
