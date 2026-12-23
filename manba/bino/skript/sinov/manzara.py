"""To'rt sinov ko'rinishi + qo'shimcha. python3 manzara.py [1 2 3 4 5 6] [lod]"""
import json, math, random, subprocess, sys
LOD = "lod" in sys.argv
OUT = "/tmp/bino_sinov/" + ("L" if LOD else "M")
def lod(items, cam):
    """docs/DUNYO.md: 60 m dan uzog'i _uzoq; katta belgilar 140 m dan."""
    if not LOD: return items
    q = []
    for i in items:
        d = math.hypot(i[1] - cam[0], i[2] - cam[2])
        r = json.load(open(f"/tmp/bino_sinov/r/{i[0]}.json"))
        lim = 60 if r["radius"] < 13 and r["tepa"] < 14.5 else 140
        if i[0] != "olov" and d - r["radius"] > lim: i = [i[0] + "_uzoq"] + i[1:]
        q.append(i)
    return q
def sah(n, items, shot, **k):
    S = dict(sun=.5, az=-40, stat=True, items=lod(items, shot["from"]), shots=[dict(w=1280, h=720, out=f"{OUT}{n}.png", **shot)])
    S.update(k); json.dump(S, open(f"{OUT}{n}.json", "w"))
    subprocess.run(["python3", "/tmp/bino_sinov/sahna.py", f"{OUT}{n}.json"])
w = [a for a in sys.argv[1:] if a.isdigit()] or list("1234")
R = random.Random(4)
if "1" in w:
    it = [["qala_darvoza", 0, 0, 0]]
    for s in (-1, 1):
        for i in range(5):
            it.append([("qala_devori", "qala_devori_tekis")[i % 2], s * (24 + 20 * i), 0, 0])
    for z in (16, 30, 45, 62):
        x = -78
        while x < 80:
            if abs(x) > 7 and not (z > 40 and -45 < x < -5):
                it.append(["uy_%d" % R.randint(1, 4), x + R.uniform(-1, 1), z + R.uniform(-2, 2), R.choice((0, 0, 90, -90, 180))])
            x += R.uniform(12, 16)
    it += [["gumbaz_toq", -26, 62, 0], ["minora_kalon", 26, 88, 0], ["tut", -13, 14, 0], ["terak", 12, 18, 0], ["terak", 15, 20, 40], ["terak", 47, 24, 9], ["tut", -40, 26, 9],
           ["arava", 9, -14, 60], ["rasta_1", -12, -7, 10], ["rasta_3", -18, -8, -5], ["rasta_2", 13.5, -7.5, -8], ["masjid_ayvon", 58, 40, 0]]
    for x, z, n, r in ((-31, -17, 3, 160), (-45, -13, 1, 180), (-58, -20, 4, 120), (-70, -14, 2, 180), (34, -16, 4, 200), (47, -12, 1, 180), (60, -19, 2, 150), (74, -14, 3, 180)):
        it.append(["uy_%d" % n, x, z, r + 180])
    it += [["tut", -37, -24, 0], ["terak", -52, -8, 0], ["terak", -55, -8, 0], ["terak", 40, -8, 0], ["tut", 27, -20, 40], ["tok_ishkom", 54, -23, 20], ["gumbaz_toq", 66, 70, 0], ["minora_vobkent", -78, 95, 0]]
    sah(1, it, {"from": [-9, 4.4, -90], "to": [1, 12, 0], "fov": 47}, az=-75, sun=.42)
if "2" in w:
    it = [["madrasa_ulugbek", 0, 45, 0], ["masjid_ayvon", 52, 8, 90], ["gumbaz_toq", -70, 60, 0], ["karvonsaroy", 78, 50, 90]]
    for z in (30, 48, 66, 84):
        for x in (-44, 42):
            it.append(["uy_%d" % R.randint(1, 4), x + R.uniform(-1, 1), z, R.choice((0, 90, -90))])
    it += [["tut", -34, 0, 0], ["tut", 37, 2, 50], ["terak", -40, 6, 0], ["terak", -43, 9, 0], ["terak", 40, 12, 0],
           ["rasta_1", -26, -14, 60], ["rasta_2", -28, -20, 75], ["rasta_3", -23, -8, 40], ["rasta_2", 28, -14, -60], ["arava", 16, -20, 130], ["quduq", -10, -20, 20]]
    sah(2, it, {"from": [-24, 3.6, -62], "to": [2, 13.5, 20], "fov": 60}, az=-55, sun=.45)
if "3" in w:
    it = [["rabot_karmana", 0, 0, 0], ["quduq", -13, -17, 30], ["terak", -17, -8, 0], ["terak", -18.5, -4, 0], ["terak", -17, 1, 50], ["tut", 16, -14, 0], ["arava", 8, -16, 70],
          ["chodir", 20, -22, -30], ["sardoba", -36, 12, -20], ["tok_ishkom", 21, -3, 90], ["uy_1", 34, 14, -20]]
    sah(3, it, {"from": [-15, 3.4, -46], "to": [0, 4.6, 0], "fov": 58}, sun=.38, az=-60)
if "4" in w:
    it = [["otov", -6, 5, 25], ["otov", 6.5, 7, -20], ["otov", 17, 2, -60], ["chodir", -15, -1, 60], ["gulxan", 0, -3, 0], ["olov", 0, -3, 0], ["quduq", 13, -7, 0], ["arava", -9.5, -6.5, 150],
          ["qoya_2", -26, 14, 0], ["xaroba_3", 34, 38, 0]]
    sah(4, it, {"from": [-4.5, 2.6, -16.5], "to": [.6, 1.7, 0], "fov": 58}, sun=.03, az=20, lights=[[0, 1.1, -3, 1, .55, .22, 2.6, 13]])
if "5" in w:
    sah(5, [["qala_xorazm", 0, 60, 20], ["xaroba_1", -30, -50, 30], ["qoya_2", 14, -62, 0]], {"from": [-20, 3.2, -95], "to": [0, 14, 60], "fov": 55}, sun=.3, az=-70)
if "6" in w:
    it = [["jar_1", -13, 0, -90, 0], ["jar_1", 13, 6, 90, 0], ["jar_2", -14, 22, -80, 0], ["jar_1", 15, 32, 96, 0], ["jar_1", -14, 42, -96, 0], ["qoya_1", 2, 56, 0], ["qoya_2", 5, 4, 0]]
    sah(6, it, {"from": [0, 3.2, -26], "to": [0, 5, 20], "fov": 60}, sun=.7, az=-30)
if "7" in w:
    sah(7, [["peshtoq_raboti_malik", 0, 0, 0], ["quduq", -9, -9, 0], ["sardoba", 34, 26, -20], ["chodir", 14, -9, -20]], {"from": [-14, 3.2, -34], "to": [2, 6.2, 0], "fov": 56}, sun=.3, az=-65)
if "8" in w:
    sah(8, [["gumbaz_toq", 0, 0, 0], ["rasta_1", -3.8, 0, 90, 0.02], ["rasta_2", 0, 4.6, 0, .02]], {"from": [1.0, 2.7, -20], "to": [0, 4.4, 0], "fov": 68})
if "9" in w:
    sah(9, [["karvonsaroy", 0, 0, 0], ["arava", 6, 2, 40]], {"from": [-8, 3.0, -9], "to": [4, 3.4, 9], "fov": 68})

if "10" in w:   # ko'cha
    it = [["uy_1", -9, 0, -90], ["uy_2", -10, 12, -90], ["uy_4", -9.5, 25, -90], ["uy_3", 11, 2, 90], ["uy_1", 9.5, 16, 90], ["uy_2", 10, 28, 90], ["tut", -4.6, 6, 0], ["terak", 6, 9.5, 0],
          ["gumbaz_toq", 0, 56, 0], ["minora_kalon", 30, 95, 0], ["rasta_1", -3.4, 19, -80], ["rasta_3", 4.2, 22, 80], ["arava", 3.6, -1.5, 20], ["rasta_2", 4, 33, 90]]
    sah(10, it, {"from": [-.6, 3.0, -15], "to": [0, 4.0, 10], "fov": 60}, az=-60)
if "11" in w:   # darvoza yaqindan
    sah(11, [["xiva_darvoza", 0, 0, 0], ["xiva_devori", 24, 0, 0], ["xiva_devori", -24, 0, 0], ["xiva_devori_tekis", 44, 0, 0], ["xiva_burji", 54, 0, 0], ["uy_3", -20, 20, 0], ["tut", 12, -8, 0]], {"from": [9, 3.2, -24], "to": [0, 5.5, 0], "fov": 62}, az=-60)
if "12" in w:
    it = [["kema", 0, 0, 80, .25], ["terak", 14, 16, 0], ["terak", 17, 18, 0], ["rabot_hazorasp", -20, 34, 20]]
    sah(12, it, {"from": [-6, 3.0, -10], "to": [1, 1.4, 2], "fov": 58})
if "13" in w:
    sah(13, [["sardoba_xaroba", 0, 0, 62], ["xaroba_2", -14, 8, 20], ["qoya_2", 11, -6, 0]], {"from": [-5, 4.4, -17], "to": [0, 2.6, 0], "fov": 58}, az=-20)

if "14" in w:
    sah(14, [["madrasa_ulugbek", 0, 45, 0], ["arava", 9, -9, 20]], {"from": [-9, 2.8, -26], "to": [2, 13, 4], "fov": 66}, az=-60)
if "15" in w:
    sah(15, [["minora_kalon", 0, 0, 0], ["uy_3", 12, 6, 0]], {"from": [-7, 3, -20], "to": [0, 25, 0], "fov": 66}, az=-60)
if "20" in w:
    X, Z = 44, 30
    it = [["qala_darvoza", 0, -Z, 0, 0]] + [["qala_burchak", x, z, r, 0] for x, z, r in ((-X, -Z, 0), (X, -Z, -90), (X, Z, 180), (-X, Z, 90))]
    it += [["qala_devori", s * 24, -Z, 0, 0] for s in (-1, 1)] + [["qala_devori_tekis" if x else "qala_devori", x, Z, 180, 0] for x in (-24, -4, 16)] + [["qala_devori_tekis", 29, Z, 180, 0]]
    it += [["qala_devori", -X, z, 90, 0] for z in (-10, 10)] + [["qala_devori", X, z, -90, 0] for z in (-10, 10)] + [["uy_3", -14, 0, 0, 0], ["uy_4", 12, 4, 0, 0]]
    S = dict(sun=.45, az=-60, fog=False, ground=True, items=it, shots=[dict(w=1280, h=720, fov=50, out="/tmp/bino_sinov/H1.png", to=[0, 2, 0], **{"from": [-60, 62, -95]}),
        dict(w=1280, h=720, fov=50, out="/tmp/bino_sinov/H2.png", to=[-20, 5, -30], **{"from": [-27, 4, -52]}), dict(w=1280, h=720, fov=60, out="/tmp/bino_sinov/H3.png", to=[-38, 6, -24], **{"from": [-12, 5, -6]})])
    json.dump(S, open("/tmp/bino_sinov/H.json", "w"))
    subprocess.run(["python3", "/tmp/bino_sinov/sahna.py", "/tmp/bino_sinov/H.json"])
