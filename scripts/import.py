"""3D model va rasmlarning Godot'ga kirish sozlamalari: rasm telefon uchun siqiladi, model ichidagi nusxalar olinmaydi.

  godot --headless --path game --import; python3 scripts/import.py; godot --headless --path game --import
"""
import glob
import os
import re

ILDIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game", "assets")
PAPKALAR = ("hayvon", "tuya", "odam", "bino", "tabiat", "ui/rasm", "ui/xarita")  # oxirgi ikkitasidan boshqasi 3D uchun
RASM = {"compress/mode": "2", "mipmaps/generate": "true", "detect_3d/compress_to": "0"}
BELGI = {"compress/mode": "0", "mipmaps/generate": "true", "detect_3d/compress_to": "0"}  # oynadagi mol rasmlari
MODEL = {"gltf/embedded_image_handling": "0", "meshes/generate_lods": "false", "meshes/create_shadow_meshes": "false",
         "meshes/ensure_tangents": "false", "meshes/light_baking": "0"}

# Tabiat papkasi: xaritalar siqilmaydi (har nuqtasi son), yer materiallari bitta fayldan qatlam-qatlam o'qiladi
XARITA = {"compress/mode": "0", "mipmaps/generate": "true", "process/fix_alpha_border": "false", "detect_3d/compress_to": "0"}
XARITALAR = ("yer_shakl.png", "yer_tur.png", "oqim.png")
QATLAMLI = {"yer_rang.webp": 9, "yer_relyef.png": 9}
QATLAM = """[remap]

importer="2d_array_texture"
type="CompressedTexture2DArray"

[deps]

source_file="res://assets/tabiat/{nom}"

[params]

compress/mode=2
compress/high_quality=false
compress/channel_pack=1
mipmaps/generate=true
slices/horizontal=1
slices/vertical={soni}
"""

for nom, qatlam in QATLAMLI.items():
    fayl = os.path.join(ILDIZ, "tabiat", nom + ".import")
    if not os.path.exists(fayl) or f"slices/vertical={qatlam}\n" not in open(fayl, encoding="utf-8").read():
        open(fayl, "w", encoding="utf-8").write(QATLAM.format(nom=nom, soni=qatlam))

soni = 0
for papka in PAPKALAR:
    for fayl in glob.glob(os.path.join(ILDIZ, papka, "**", "*.import"), recursive=True):
        nomi = os.path.basename(fayl)[:-len(".import")]
        if nomi in QATLAMLI:
            continue
        sozlama = XARITA if nomi in XARITALAR else BELGI if papka.startswith("ui/") and nomi.endswith(".png") else (MODEL if nomi.endswith(".glb") else RASM)
        matn = eski = open(fayl, encoding="utf-8").read()
        for kalit, qiymat in sozlama.items():
            matn = re.sub(rf"^{re.escape(kalit)}=.*$", f"{kalit}={qiymat}", matn, flags=re.M)
        if matn != eski:
            open(fayl, "w", encoding="utf-8").write(matn)
            soni += 1
print(f"import sozlamasi yangilandi: {soni} fayl")
