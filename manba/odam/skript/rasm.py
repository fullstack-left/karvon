"""GLB larni Blender (oynasiz, Cycles) bilan rasmga oladi.
rasm.py chiqish.png eni boyi masshtab(m) markaz_x markaz_z  qism...   qism = glb|x|burchak|klip|kadr|y|z"""
import sys, math
import bpy
from mathutils import Matrix, Vector, Euler
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
out,W,H,sc,cx,cz=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),float(sys.argv[6])
S.render.fps=30
for it in sys.argv[7:]:
    p=it.split('|')
    before=set(bpy.data.objects); ba=set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=p[0])
    new=[o for o in bpy.data.objects if o not in before]
    e=bpy.data.objects.new('e',None); S.collection.objects.link(e)
    for o in new:
        if o.parent is None: o.parent=e
        if o.type=='MESH' and not o.find_armature(): o.hide_render=True
        if o.name.startswith('Icosphere'): o.hide_render=True
    e.location=(float(p[1]),float(p[5]) if len(p)>5 else 0,float(p[6]) if len(p)>6 else 0); e.rotation_euler=(0,0,math.radians(float(p[2])))
    arm=[o for o in new if o.type=='ARMATURE'][0]
    if arm.animation_data:
        arm.animation_data.action=None
        for t in arm.animation_data.nla_tracks: t.mute=True
    for b in arm.pose.bones: b.matrix_basis.identity()
    if len(p)>4 and p[3]:
        a=[x for x in bpy.data.actions if x not in ba and x.name.split('_Skelet')[0].startswith(p[3])][0]
        arm.animation_data.action=a
        if a.slots: arm.animation_data.action_slot=a.slots[0]
        fr=float(p[4]); a0=a.frame_range[0]
        # bake pose at frame: evaluate then copy
        S.frame_set(int(a0+fr)); bpy.context.view_layer.update()
        M={b.name:b.matrix_basis.copy() for b in arm.pose.bones}
        arm.animation_data.action=None
        for b in arm.pose.bones: b.matrix_basis=M[b.name]
fl=bpy.data.meshes.new('f'); fl.from_pydata([(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[],[(0,1,2,3)]); fo=bpy.data.objects.new('f',fl); S.collection.objects.link(fo)
m=bpy.data.materials.new('yer'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.52,.40,.27,1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=1; fl.materials.append(m)
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.62,.74,.95,1); b.inputs[1].default_value=.75
l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); l.data.energy=3.0; l.data.color=(1,.94,.84); l.data.angle=.06; l.rotation_euler=(math.radians(48),0,math.radians(-38)); S.collection.objects.link(l)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); c.data.type='ORTHO'; c.data.ortho_scale=sc
el=math.radians(6); c.location=(cx,-8*math.cos(el),cz+8*math.sin(el)); c.rotation_euler=(math.pi/2-el,0,0); S.collection.objects.link(c); S.camera=c
S.render.engine='CYCLES'; S.cycles.samples=16; S.cycles.use_denoising=True; S.cycles.max_bounces=3; S.view_settings.view_transform='Standard'
S.render.resolution_x=W; S.render.resolution_y=H; S.render.filepath=out; S.render.use_persistent_data=False
bpy.ops.render.render(write_still=True)
