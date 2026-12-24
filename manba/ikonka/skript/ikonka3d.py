"""Ilova ikonkasi: yulduzli tuya sirlangan koshin bo'lib, zarhal yulduz ustida.
   /tmp/bv/bin/python ikonka3d.py [hammasi|old|fon] chiqish.png [olcham] [namuna]"""
import bpy, math, os, re, sys, random
QISM, OUT = sys.argv[1], sys.argv[2]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 512
SMP = int(sys.argv[4]) if len(sys.argv) > 4 else 48
H = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0 # kadrning yarmi, birlikda
SVG = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'belgi-fonsiz.svg')).read()
random.seed(5)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple((x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4) for x in c) + (1,)

def mat(name, col, rough=.22, metal=0, coat=1.0, emit=0, dark=None, bump=.12, scale=6.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .06
    if emit: b.inputs['Emission Color'].default_value = lin(col); b.inputs['Emission Strength'].default_value = emit
    tc = nt.nodes.new('ShaderNodeTexCoord'); no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = scale; no.inputs['Detail'].default_value = 4
    nt.links.new(tc.outputs['Object'], no.inputs['Vector'])
    if dark: # sir qalin joyda to'q
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs['A'].default_value = lin(dark); mix.inputs['B'].default_value = lin(col)
        r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .35; r.inputs['From Max'].default_value = .62
        nt.links.new(no.outputs['Fac'], r.inputs['Value']); nt.links.new(r.outputs['Result'], mix.inputs['Factor']); nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    if bump:
        bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = bump; bu.inputs['Distance'].default_value = .03
        nt.links.new(no.outputs['Fac'], bu.inputs['Height']); nt.links.new(bu.outputs['Normal'], b.inputs['Normal'])
    return m

def shakl(name, loops, z, ext, bev, m, res=4):
    """2D yopiq chiziqlar (birinchisi tashqi, qolgani teshik) -> qirrasi yumaloq relyef."""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = ext; c.bevel_depth = bev; c.bevel_resolution = res; c.offset = -bev
    for L in loops:
        s = c.splines.new('POLY'); s.points.add(len(L)-1)
        for p, q in zip(s.points, L): p.co = (q[0], q[1], 0, 1)
        s.use_cyclic_u = True
    o = bpy.data.objects.new(name, c); o.location.z = z; sc.collection.objects.link(o); c.materials.append(m); return o

def yol(d):
    """M L C Z va aylana (a) -> nuqtalar ro'yxati"""
    out = []; cur = None
    for sub in re.findall(r'M[^M]*', d):
        t = re.findall(r'[MLCZa]|-?[\d.]+', sub); i = 0; L = []; k = None
        while i < len(t):
            if t[i].isalpha(): k = t[i]; i += 1
            if k == 'Z': break
            if k in 'ML': cur = (float(t[i]), float(t[i+1])); L.append(cur); i += 2; k = 'L' if k == 'M' else k
            elif k == 'C':
                p = [(float(t[i+2*j]), float(t[i+2*j+1])) for j in range(3)]; a = cur
                for q in range(1, 13):
                    u = q/12; L.append(tuple((1-u)**3*a[x]+3*(1-u)**2*u*p[0][x]+3*(1-u)*u*u*p[1][x]+u**3*p[2][x] for x in (0, 1)))
                cur = p[2]; i += 6
            elif k == 'a':
                r = float(t[i]); c0 = (cur[0]+r, cur[1]); L = [(c0[0]+r*math.cos(g*math.tau/40), c0[1]+r*math.sin(g*math.tau/40)) for g in range(40)]; break
        out.append(L)
    return out

paths = re.findall(r'd="([^"]+)"', SVG); tana, bosh = yol(paths[0]), yol(paths[1])
# kvadrat -1..1; tuya
W = 1.50; k = W/884; X0, Y0 = 442, 262
DX, DY = 0.0, -.03
T = lambda L: [((x-X0)*k+DX, -(y-Y0)*k+DY) for x, y in L]
tana, bosh = [T(L) for L in tana], [T(L) for L in bosh]

firuza = [mat('f%d' % i, c, dark=d) for i, (c, d) in enumerate([('#14B3AA', '#0C8A8F'), ('#22CFC0', '#14A3A2'), ('#0FA0B4', '#0B7A97')])]
kobalt = mat('kobalt', '#2456DC', dark='#1A3BA8')
zar = mat('zar', '#F2B233', rough=.2, metal=1, coat=.3, bump=.05)
sariq = mat('sariq', '#FFC21F', rough=.18, dark='#FFB51A', bump=.05)
sariq2 = mat('sariq2', '#F58A0E', rough=.18, dark='#F27F0A', bump=.05)
toq = mat('toq', '#33164A', rough=.14, dark='#26103A', bump=.05)
oq = mat('oq', '#FFFaf0', rough=.2, dark='#E9DFCB', bump=.06)
nur = mat('nur', '#FFDF7A', emit=1.6, bump=0)

def P(r, a): return (r*math.cos(a), r*math.sin(a)+DY*0)
def yulduz(n, R, r, a0=0): return [P(R if i % 2 == 0 else r, a0+math.pi*i/n) for i in range(2*n)]
C = (0, .02)
def sur(L, c=C): return [(x+c[0], y+c[1]) for x, y in L]

if QISM in ('hammasi', 'fon'):
    # choklar: zarhal taglik; ustida sirlangan bo'laklar
    bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 0, -.12)); bpy.context.object.data.materials.append(zar)
    n = 16; g = .012
    def bolak(r0, r1, i, m, z=-.1, a=0):
        a0, a1 = math.tau*(i+a)/n, math.tau*(i+1+a)/n; d0, d1 = g/max(r0, .05), g/r1
        L = [P(r0, a0+d0)]+[P(r1, a0+d1+(a1-a0-2*d1)*q/6) for q in range(7)]+[P(r0, a1-d0)]
        shakl('b', [sur(L)], z, .02, .014, m)
    for i in range(n):
        bolak(.3, .985, i, firuza[1] if i % 2 else firuza[0])
        bolak(1.012, 1.30, i, kobalt if i % 2 == 0 else firuza[2])
        bolak(1.33, 1.72, i, firuza[2] if i % 2 == 0 else kobalt)
        bolak(1.75, 2.3, i, kobalt if i % 2 == 0 else firuza[0])
if QISM in ('hammasi', 'old'):
    shakl('hoshiya', [sur(yulduz(8, .96, .735, math.pi/8))], -.05, .03, .02, zar)
    shakl('yulduz', [sur(yulduz(8, .905, .695, math.pi/8))], -.02, .04, .03, sariq)
    # har uchi ikki qirra: biri yorug', biri to'q (kompas gulidek)
    Y = yulduz(8, .875, .672, math.pi/8)
    for q in range(16):
        a, b = Y[q], Y[(q+1) % 16]; c = P(.02, math.atan2(a[1]+b[1], a[0]+b[0])); m = [(x+y+z)/3 for x, y, z in zip(a, b, c)]
        L = [(x+(m[0]-x)*.03, y+(m[1]-y)*.03) for x, y in (a, b, c)]
        shakl('qirra', [sur(L)], .035, .012, .008, sariq if q % 2 else sariq2)
    shakl('tana_h', [tana[0]], .085, .012, .012, zar).data.offset = .014
    shakl('bosh_h', [bosh[0]], .085, .012, .012, zar).data.offset = .014
    shakl('tana', tana[:1], .12, .058, .019, toq)
    shakl('bosh', [bosh[0]] + ([bosh[2]] if len(bosh) > 2 else []), .13, .062, .016, oq)
    for L in tana[1:] + bosh[1:2]:
        cx = sum(p[0] for p in L)/len(L); cy = sum(p[1] for p in L)/len(L); r = max(max(p[0] for p in L)-cx, 15.5*k)
        shakl('hal', [[(cx+r*1.9*math.cos(q*math.tau/40), cy+r*1.9*math.sin(q*math.tau/40)) for q in range(40)]], .19, .02, .012, zar)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=r*1.5, location=(cx, cy, .205)); o = bpy.context.object; o.scale.z = .55
        for f in o.data.polygons: f.use_smooth = True
        o.data.materials.append(nur)

cam = bpy.data.cameras.new('c'); cam.type = 'PERSP'; cam.lens = 100; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co)
co.location = (0, 0, H*2*100/36); sc.camera = co   # z=0 da kadr eni 2
def chiroq(loc, e, s, c):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = s; l.color = c; o = bpy.data.objects.new('l', l); o.location = loc
    from mathutils import Vector
    o.rotation_euler = (Vector((0, 0, 0))-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
chiroq((-2.2, 2.8, 3.2), 175, 1.6, (1, .97, .92)); chiroq((2.8, -1.6, 2.6), 40, 2.4, (.7, .85, 1)); chiroq((0, 3.4, .9), 40, 1.2, (1, .9, .7))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .68, .85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .45
sc.render.engine = 'CYCLES'; sc.cycles.samples = SMP; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'; sc.cycles.max_bounces = 4
sc.render.resolution_x = sc.render.resolution_y = N; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
