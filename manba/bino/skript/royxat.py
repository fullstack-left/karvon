"""royxat.json: har fayl uchun o'lcham, uchburchak, radius va map.json dagi joylar. yasa.py dan keyin ishga tushiriladi."""
import json
import os

UY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = "/tmp/bino_sinov/r/"
# nom: (izoh, joylar, yaqin nusxa necha metrgacha, o'tish yo'li [eni, balandligi] yoki None)
K = {
    "minora_kalon": ("Minorai Kalon", ["buxoro"], 140, None),
    "minora_vobkent": ("Vobkent minorasi", ["vobkent"], 140, None),
    "qala_devori": ("Shahar devori, 20 m, o'rtasida burj", ["buxoro", "samarqand"], 90, None),
    "qala_devori_tekis": ("Shahar devori, 20 m, burjsiz, yemirilgan", ["buxoro", "samarqand", "dabusiya"], 90, None),
    "qala_burji": ("Alohida burj: devor choklari ustiga", ["buxoro", "samarqand"], 90, None),
    "qala_burchak": ("Devor burchagi, uchlari 10 m", ["buxoro", "samarqand"], 90, None),
    "qala_darvoza": ("Shahar darvozasi, 28 m", ["buxoro", "samarqand"], 140, [5.0, 7.4]),
    "xiva_devori": ("Xiva devori, oqish paxsa", ["xiva"], 90, None),
    "xiva_devori_tekis": ("Xiva devori, burjsiz", ["xiva"], 90, None),
    "xiva_burji": ("Xiva burji", ["xiva"], 90, None),
    "xiva_burchak": ("Xiva devori burchagi", ["xiva"], 90, None),
    "xiva_darvoza": ("Xiva darvozasi", ["xiva"], 140, [5.0, 7.4]),
    "peshtoq_raboti_malik": ("Raboti Malik peshtog'i va yarim ustunli devor", ["raboti_malik"], 140, [5.7, 10.0]),
    "sardoba": ("Gumbazli suv ombori", ["raboti_malik", "karmana"], 90, None),
    "sardoba_xaroba": ("Yarmi qulagan sardoba", ["eski_sardoba"], 90, None),
    "quduq": ("Quduq, oxur bilan", ["qarnob_qudugi", "quruq_quduq", "raboti_malik", "amul", "kechuv", "oq_tepa", "hazorasp"], 60, None),
    "karvonsaroy": ("Katta karvonsaroy, 40 x 40 m, hovlisiga kiriladi", ["rustam_saroyi", "buxoro", "samarqand", "xiva"], 120, [4.4, 6.8]),
    "rabot_dabusiya": ("Dabusiya qal'a-raboti", ["dabusiya", "amul"], 100, [3.6, 5.6]),
    "rabot_karmana": ("Karmana raboti, g'ishtin", ["karmana"], 100, [3.6, 5.6]),
    "rabot_hazorasp": ("Hazorasp, Xorazm paxsasi", ["hazorasp"], 100, [3.6, 5.6]),
    "madrasa_ulugbek": ("Ulug'bek madrasasi, Registon", ["samarqand"], 160, None),
    "gumbaz_toq": ("Gumbazli bozor chorrahasi, to'rt tomondan o'tiladi", ["buxoro", "samarqand"], 120, [5.2, 6.7]),
    "masjid_ayvon": ("Yog'och ustunli ayvonli masjid", ["xiva", "buxoro", "samarqand"], 80, None),
    "uy_1": ("Bir xonali uy", ["samarqand", "buxoro", "xiva", "vobkent", "qarnob_ovuli"], 60, None),
    "uy_2": ("Ayvonli uy", ["samarqand", "buxoro", "xiva", "vobkent"], 60, None),
    "uy_3": ("Hovlili uy", ["samarqand", "buxoro", "xiva", "vobkent", "qarnob_ovuli"], 60, None),
    "uy_4": ("Boloxonali uy", ["samarqand", "buxoro", "xiva"], 60, None),
    "rasadxona": ("Ulug'bek rasadxonasi", ["rasadxona"], 160, None),
    "qala_xorazm": ("Tepalikdagi cho'l qal'asi (tepaligi bilan)", ["ayozqala"], 160, None),
    "qala_xorazm_past": ("Tekislikdagi cho'l qal'asi", ["tuproqqala", "jonbosqala"], 140, None),
    "xaroba_1": ("Burchak devor qoldig'i", ["tashlandiq_bog", "tuproqqala", "dabusiya"], 60, None),
    "xaroba_2": ("Ravoqli devor qoldig'i", ["tashlandiq_bog", "tuproqqala"], 60, [1.9, 3.3]),
    "xaroba_3": ("Burj qoldig'i", ["qorovul_tepa", "oq_tepa"], 80, None),
    "otov": ("O'tov", ["qarnob_ovuli", "oq_tepa", "kechuv"], 60, None),
    "chodir": ("Karvon chodiri", ["bori_qarorgohi", "qarnob_qudugi", "qirq_tuya"], 60, None),
    "gulxan": ("Gulxan o'chog'i, qozon", ["bori_qarorgohi", "qarnob_ovuli", "oq_tepa"], 40, None),
    "olov": ("Gulxan alangasi, olov.tres bilan", ["bori_qarorgohi", "qarnob_ovuli", "oq_tepa"], 200, None),
    "rasta_1": ("Ziravor va don rastasi", ["samarqand", "buxoro", "xiva"], 50, None),
    "rasta_2": ("Gilam va mato rastasi", ["samarqand", "buxoro", "xiva"], 50, None),
    "rasta_3": ("Kulol rastasi", ["samarqand", "buxoro", "xiva"], 50, None),
    "arava": ("Ikki g'ildirakli arava", ["samarqand", "buxoro", "xiva", "karmana"], 50, None),
    "kema": ("Amudaryo kechuv kemasi, 14 m; y=0 suv sathi", ["amul", "kechuv"], 80, None),
    "tut": ("Tut daraxti", ["samarqand", "buxoro", "xiva", "tashlandiq_bog", "karmana"], 50, None),
    "terak": ("Terak", ["samarqand", "buxoro", "xiva", "karmana", "kechuv"], 60, None),
    "tok_ishkom": ("Tok ishkomi", ["tashlandiq_bog", "samarqand", "buxoro"], 50, [2.0, 2.4]),
    "jar_1": ("Jar yoni, 26 x 12 m", ["tuyamoyin", "benetnash_jari"], 90, None),
    "jar_2": ("Jar yoni, 20 x 8.5 m, chekka bo'lak", ["tuyamoyin", "benetnash_jari", "kohna_kanal"], 90, None),
    "qoya_1": ("Qoya ustuni, 10 m", ["tuyamoyin", "sarob_vodiysi", "benetnash_jari"], 90, None),
    "qoya_2": ("Xarsanglar to'pi", ["tuyamoyin", "benetnash_jari", "bori_qarorgohi"], 60, None),
}
glb = {f[:-4] for f in os.listdir(UY + "/glb") if f.endswith(".glb")}
joy = json.load(open("/home/claude/karvon/game/data/map.json"))["places"]
chiq = {}
for n, (izoh, joylar, yaqin, yol) in K.items():
    a = json.load(open(f"{R}{n}.json"))
    assert all(j in joy for j in joylar), (n, joylar)
    q = {"izoh": izoh, "olcham_m": dict(zip(("eni", "balandligi", "boyi"), a["hajm"])), "radius_m": a["radius"],
         "uchburchak": {"yaqin": a["uch"]}, "material": a["material"], "joylar": joylar}
    if n + "_uzoq" in glb:
        q["uchburchak"]["uzoq"] = json.load(open(f"{R}{n}_uzoq.json"))["uch"]
        q["yaqin_nusxa_m"] = yaqin
    if yol:
        q["otish_m"] = {"eni": yol[0], "balandligi": yol[1]}
    chiq[n] = q
yoq = glb - set(K) - {n + "_uzoq" for n in K}
assert not yoq, yoq
bor = {j for v in chiq.values() for j in v["joylar"]}
print("modeli yo'q joylar:", sorted(set(joy) - bor))
with open(UY + "/royxat.json", "w") as f:
    f.write("{\n" + ",\n".join(f' "{k}": {json.dumps(v, ensure_ascii=False)}' for k, v in chiq.items()) + "\n}\n")
for k, v in chiq.items():
    print(f'{k:22} {v["uchburchak"]["yaqin"]:5} / {v["uchburchak"].get("uzoq", "-"):>4}  {v["olcham_m"]["eni"]} x {v["olcham_m"]["boyi"]} x {v["olcham_m"]["balandligi"]}  r {v["radius_m"]}')
