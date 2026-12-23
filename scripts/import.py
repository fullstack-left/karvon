"""3D model va rasmlarning Godot'ga kirish sozlamalari: rasm telefon uchun siqiladi, model ichidagi nusxalar olinmaydi.

  godot --headless --path game --import; python3 scripts/import.py; godot --headless --path game --import
"""
import glob
import os
import re

ILDIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game", "assets")
PAPKALAR = ("tuya", "odam", "bino")  # shu papkalardagi fayllar 3D uchun
RASM = {"compress/mode": "2", "mipmaps/generate": "true", "detect_3d/compress_to": "0"}
MODEL = {"gltf/embedded_image_handling": "0", "meshes/generate_lods": "false", "meshes/create_shadow_meshes": "false",
         "meshes/ensure_tangents": "false", "meshes/light_baking": "0"}

soni = 0
for papka in PAPKALAR:
    for fayl in glob.glob(os.path.join(ILDIZ, papka, "**", "*.import"), recursive=True):
        matn = eski = open(fayl, encoding="utf-8").read()
        for kalit, qiymat in (RASM if fayl.endswith(".png.import") else MODEL).items():
            matn = re.sub(rf"^{re.escape(kalit)}=.*$", f"{kalit}={qiymat}", matn, flags=re.M)
        if matn != eski:
            open(fayl, "w", encoding="utf-8").write(matn)
            soni += 1
print(f"import sozlamasi yangilandi: {soni} fayl")
