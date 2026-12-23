"""Charxobod binolarini Karvon uchun yengillashtiradi (Blender oynasiz ishlaydi).

  pip install bpy
  python3 scripts/bino.py bino.blend chiqish_papkasi

Har bino: zamonaviy qismlar olib tashlanadi, hammasi bitta to'rga yig'iladi, uchburchak kamayadi.
Rang nuqtalarga yoziladi, shuning uchun jami ikki material: "rang" va "naqsh" (koshin).
Uzoqdan ko'rish uchun `_uzoq` nusxasi ham chiqadi.
"""
import math
import os
import sys

import bpy  # bmesh shundan keyin ochiladi
import bmesh

# nom: (kolleksiya, yaqin nusxa uchburchagi, uzoq nusxa uchburchagi)
BINO = {
    "hovli": ("hovli", 6000, 700),
    "ayvonli_uy": ("garaj_uy", 2500, 250),
    "dokon": ("dokon", 3000, 300),
    "madrasa": ("maktab", 7000, 700),
    "minora": ("soat_minorasi", 4000, 400),
    "darvoza": ("darvoza_katta", 1800, 200),
    "devor": ("devor", 300, 40),
    "supa": ("supa", 500, 60),
    "ishkom": ("ishkom", 1200, 120),
}
# 15-asrda bo'lmagan narsalar, temir panjara va (alohida qo'yiladigan) daraxt: nomida shu so'z bo'lsa, olinmaydi
ZAMONAVIY = ("svetofor", "siferblat", "yukchi", "tamga", "asfalt", "chiziq", "konus", "zebra", "kichik",
             "panjara", "chinor")
ZAMONAVIY_MATERIAL = ("asfalt", "chiziq", "bordyur", "svetofor")
# Multfilm ranglari cho'l rangiga yaqinlashtiriladi
TUPROQ = (0.62, 0.45, 0.28)
TUPROQ_ULUSHI = 0.35


def material_rangi(m):
    """Materialning o'rtacha rangi. Naqshlilar uchun asosiy rang olinadi."""
    if not m or not m.node_tree:
        return (0.6, 0.5, 0.4)
    for n in m.node_tree.nodes:
        if n.bl_idname == "ShaderNodeRGB":
            return tuple(n.outputs[0].default_value)[:3]
    for n in m.node_tree.nodes:
        if n.bl_idname == "ShaderNodeTexBrick":
            return tuple(n.inputs["Color1"].default_value)[:3]
    for n in m.node_tree.nodes:
        if n.bl_idname == "ShaderNodeBsdfPrincipled" and not n.inputs["Base Color"].is_linked:
            return tuple(n.inputs["Base Color"].default_value)[:3]
    for n in m.node_tree.nodes:
        if n.bl_idname == "ShaderNodeValToRGB":
            e = n.color_ramp.elements
            return tuple(e[len(e) // 2].color)[:3]
    return (0.6, 0.5, 0.4)


def yumshat(c, naqsh):
    if naqsh:
        return (1.0, 1.0, 1.0)
    t = TUPROQ_ULUSHI
    return tuple(a * (1 - t) + b * t for a, b in zip(c, TUPROQ))


def uchburchak(me):
    me.calc_loop_triangles()
    return len(me.loop_triangles)


def yig(kol, rang, naqsh):
    """Kolleksiyadagi kerakli obyektlardan bitta to'r yasaydi."""
    bm = bmesh.new()
    bm.loops.layers.float_color.new("Col")
    bm.loops.layers.uv.new("UVMap")
    for o in list(kol.all_objects):  # nusxa: sikl ichida to'r yaratilsa, Blender ro'yxatni yangilaydi
        if o.type != "MESH" or any(z in o.name.lower() for z in ZAMONAVIY):
            continue
        mats = [s.material for s in o.material_slots] or [None]
        boshi = len(bm.faces)
        me = o.data.copy()
        me.transform(o.matrix_world)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        # from_mesh yangi qatlam qo'shishi mumkin, shuning uchun havolalar har safar qayta olinadi
        lay, uv = bm.loops.layers.float_color["Col"], bm.loops.layers.uv["UVMap"]
        bm.faces.ensure_lookup_table()
        yomon = []
        for f in bm.faces[boshi:]:
            m = mats[min(f.material_index, len(mats) - 1)]
            nom = m.name.lower() if m else ""
            if any(z in nom for z in ZAMONAVIY_MATERIAL):
                yomon.append(f)
                continue
            n = "girih" in nom
            c = yumshat(material_rangi(m), n)
            f.material_index = 1 if n else 0
            for lp in f.loops:
                lp[lay] = (*c, 1.0)
                p = lp.vert.co
                lp[uv].uv = ((p.x + p.y) * 2.4, (p.z + 0.5 * p.y) * 2.4)
        bmesh.ops.delete(bm, geom=yomon, context="FACES")
    me = bpy.data.meshes.new(kol.name + "_yig")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(rang)
    me.materials.append(naqsh)
    return me


def yengillat(me, nom, maqsad):
    """Avval tekis yuzalar qo'shiladi, keyin kerak bo'lsa qolgani siqiladi."""
    o = bpy.data.objects.new(nom, me.copy())
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new("choc", "WELD")
    m.merge_threshold = 0.004
    m = o.modifiers.new("tekis", "DECIMATE")
    m.decimate_type = "DISSOLVE"
    m.angle_limit = math.radians(12)
    m.delimit = {"MATERIAL"}
    m = o.modifiers.new("uch", "TRIANGULATE")
    bpy.context.view_layer.update()
    e = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    n = uchburchak(e)
    o.modifiers.clear()
    o.data = e
    if n > maqsad:
        m = o.modifiers.new("siq", "DECIMATE")
        m.ratio = maqsad / n
        bpy.context.view_layer.update()
        o.data = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        o.modifiers.clear()
    for p in o.data.polygons:
        p.use_smooth = False
    # Faol rang belgilanmasa, glTF eksporti rangni tashlab ketadi
    ranglar = o.data.color_attributes
    ranglar.active_color_index = ranglar.render_color_index = ranglar.find("Col")
    return o


def koshin_rasmi():
    """Koshin naqshi: 128x128, uzluksiz takrorlanadi (asl shaderdagi yulduz naqshining o'zi)."""
    n = 128
    img = bpy.data.images.new("koshin", n, n)
    px = []
    for j in range(n):
        for i in range(n):
            a, b = abs(i / n - 0.5), abs(j / n - 0.5)
            d = min(max(a, b), (a + b) * 0.707)
            if d < 0.13:
                c = (0.05, 0.12, 0.55)
            elif d < 0.33:
                c = (0.03, 0.45, 0.45)
            else:
                c = (0.85, 0.80, 0.68)
            px += [*[x ** (1 / 2.2) for x in c], 1.0]
    img.pixels = px
    img.pack()
    return img


def materiallar():
    rang = bpy.data.materials.new("rang")
    naqsh = bpy.data.materials.new("naqsh")
    for m in (rang, naqsh):
        m.use_nodes = True
        m.use_backface_culling = True
        t = m.node_tree
        b = t.nodes["Principled BSDF"]
        b.inputs["Roughness"].default_value = 0.95
        if m is rang:
            v = t.nodes.new("ShaderNodeVertexColor")
            v.layer_name = "Col"
            t.links.new(v.outputs["Color"], b.inputs["Base Color"])
        else:
            i = t.nodes.new("ShaderNodeTexImage")
            i.image = koshin_rasmi()
            t.links.new(i.outputs["Color"], b.inputs["Base Color"])
    return rang, naqsh


def main():
    manba, chiq = sys.argv[-2], sys.argv[-1]
    os.makedirs(chiq, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=manba, use_scripts=False)
    for c in bpy.data.collections:
        if c.name not in {x.name for x in bpy.context.scene.collection.children_recursive}:
            bpy.context.scene.collection.children.link(c)
    bpy.context.view_layer.update()
    rang, naqsh = materiallar()
    for nom, (kol, yaqin, uzoq) in BINO.items():
        me = yig(bpy.data.collections[kol], rang, naqsh)
        asl = uchburchak(me)
        for qosh, maqsad in (("", yaqin), ("_uzoq", uzoq)):
            o = yengillat(me, nom + qosh, maqsad)
            bpy.ops.object.select_all(action="DESELECT")
            o.select_set(True)
            fayl = os.path.join(chiq, nom + qosh + ".glb")
            bpy.ops.export_scene.gltf(filepath=fayl, use_selection=True, export_vertex_color="ACTIVE",
                                      export_all_vertex_colors=False)
            if b"COLOR_0" not in open(fayl, "rb").read(20000):
                sys.exit(f"XATO: {fayl} rangsiz chiqdi")
            print(f"BINO {nom + qosh:18} {asl:6} -> {uchburchak(o.data):5} uchburchak, "
                  f"{os.path.getsize(fayl) // 1024} KB")


main()
