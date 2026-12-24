# Hayvon va odamlar: tayyor modellardan. O'yindagi modeli yangilansa, shu skript qayta chiqaradi.
from umumiy import *
O = '/home/claude/karvon/game/assets/odam'; H = '/home/claude/sanat/odam/tekstura'; TU = '/home/claude/karvon/game/assets/tuya'
S = '/home/claude/sanat'


def odam(nom, hd=True, loc=(0, 0, 0), bur=0, bosh=(0, 0, 0), qurol=False, s=1.):
    n = nom + ('_hd' if hd else '')
    y = glb(f'{O}/{n}.glb', f'{H}/{n}.png' if hd else f'{O}/{nom}.png', f'{H}/{n}_n.png' if hd else f'{O}/{nom}_n.png', f'{H}/{n}_orm.png' if hd else None)
    a = next(o for o in y if o.type == 'ARMATURE'); b = a.pose.bones['Head']; b.rotation_mode = 'XYZ'; b.rotation_euler = bosh
    for k in ('Left', 'Right'):   # qo'llar yon tomonga tushsin
        q = a.pose.bones[k + 'UpperArm']; m = q.matrix.copy(); z = 1 if k == 'Left' else -1
        q.matrix = Matrix.Translation(m.translation) @ Matrix.Rotation(.50 * z, 4, 'Y') @ Matrix.Translation(-m.translation) @ m; bpy.context.view_layer.update()
    for o in list(y):
        if o.type == 'MESH' and '_qurol' in o.name and not qurol: y.remove(o); bpy.data.objects.remove(o)
    ild = [o for o in y if o.parent is None]
    for o in ild:
        o.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(bur, 4, 'Z') @ Matrix.Scale(s, 4) @ o.matrix_world
    bpy.context.view_layer.update(); return y


def karvonboshi():
    yangi(az=30, el=7, soya=False, byust=True, exp=.22, tor=lambda P: P[:, 2] > 1.27); odam('karvonboshi', bosh=(-.02, .12, 0)); chiz('karvonboshi')


def qoriqchi():
    yangi(az=30, el=5, soya=False, byust=True, exp=.22, tor=lambda P: (P[:, 2] > 1.27) & (P[:, 2] < 1.96)); y = odam('qoriqchi', qurol=True)
    q = next(o for o in y if '_qurol' in o.name); q.modifiers.clear(); q.parent = None   # nayza yelka yonida tik
    V = np.array([v.co[:] for v in q.data.vertices]); c = V.mean(0); lo, hi = V[:, 1].argmin(), V[:, 1].argmax(); uch = V[lo if c[1] - V[lo, 1] < V[hi, 1] - c[1] else hi]; k = 1 if uch[1] > c[1] else -1   # uchi — nuqtasi zich tomon
    q.matrix_world = Matrix.Translation((.31, -.02, 1.93)) @ Matrix.Rotation(-.10, 4, 'Y') @ Matrix.Rotation(k * pi / 2, 4, 'X') @ Matrix.Translation(-Vector((c[0], uch[1], c[2])))
    chiz('qoriqchi')


def yolboshchi():
    yangi(az=30, el=6, soya=False, byust=True, exp=.22, tor=lambda P: (P[:, 2] > 1.25)); odam('dehqon', False, bosh=(-.05, .15, 0))
    # hassa va fonar: yo'l boshlovchi belgisi
    yo = mat('#8a5a2c', '#55300f', .6, cho=(12, 12, 1.5), qirra=.4, ao=.5, aod=.05); je = mat('#c98f35', '#6b4210', .32, metal=.9, var=.3, scale=20, ao=.6, aod=.04)
    x = .36; y = -.10; arqon([(x + .05, y, .9), (x + .01, y, 1.35), (x, y, 1.74), (x - .02, y - .03, 1.80), (x - .06, y - .06, 1.815), (x - .10, y - .09, 1.79)], .017, yo, 1)
    c = (x - .10, y - .09, 1.55); arqon([(c[0], c[1], 1.79), (c[0], c[1], 1.70)], .006, je, 1)
    aylanma([(0, .155), (.012, .15), (.02, .135), (.062, .11), (.07, .10), (.045, .098), (.0, .098)], je, 32, 24).location = c
    aylanma([(0, -.012), (.06, -.012), (.066, .0), (.05, .012), (0, .012)], je, 32, 16).location = c
    aylanma([(.0, .01), (.022, .012), (.046, .055), (.034, .10), (0, .1)], nur('#ffb640', 2.6), 32, 24).location = c
    for i in range(6):
        a = i * pi / 3; arqon([(c[0] + r * cos(a), c[1] + r * sin(a), c[2] + z) for r, z in ((.052, .005), (.058, .055), (.055, .105))], .005, je, 1)
    li = bpy.data.lights.new('f', 'POINT'); li.energy = 1.6; li.color = (1, .62, .25); li.shadow_soft_size = .05; o = bpy.data.objects.new('f', li); bpy.context.scene.collection.objects.link(o); o.location = (c[0] - .02, c[1] - .12, c[2] + .05)
    chiz('yolboshchi')


def odamlar():
    yangi(az=12, el=8, soya=False, byust=True, exp=.22, tor=lambda P: (P[:, 2] > 1.38) & (abs(P[:, 0]) < .46))
    odam('xolmat', True, (.03, -.42, -.10), .3); odam('dehqon', False, (-.27, .05, .03), .5); odam('rustam', False, (.31, .05, .04), .1); chiz('odamlar')


def hayvon(gl, tek, anj, anj_tek, qoldir, amal='turish-loop', kadr=.1, orm=None, bur=0, loc=(0, 0, 0), s=1., m=None, m2=None):
    y = glb(gl); arm = next(o for o in y if o.type == 'ARMATURE'); mt = m or teks_m(tek, rough=.62, ao=.55, aod=.16, sheen=.25)
    for o in list(y):
        if o.type == 'MESH':
            if '_yaqin' not in o.name: y.remove(o); bpy.data.objects.remove(o); continue
            o.data.materials.clear(); o.data.materials.append(mt)
    poz(arm, amal, kadr); z = glb(anj); ma = m2 or teks_m(anj_tek, rough=.6, ao=.6, aod=.08); ch = []
    for o in z:
        if o.type == 'MESH' and o.name.split('.')[0] in qoldir: o.data.materials.clear(); o.data.materials.append(ma); ch.append(o)
        else: o.hide_render = True
    ulash(ch, arm); T = Matrix.Translation(loc) @ Matrix.Rotation(bur, 4, 'Z') @ Matrix.Scale(s, 4)
    for o in [arm] + ch: o.matrix_world = T @ o.matrix_world
    bpy.context.view_layer.update(); return y, arm, ch


def tuya():
    yangi(az=48, el=6, soya=False, byust=True, exp=.22, tor=lambda P: (P[:, 2] > 1.02) & (P[:, 1] < .22))
    hayvon(f'{TU}/tuya.glb', f'{TU}/tuya_oddiy.png', f'{TU}/yuk.glb', f'{TU}/yuk.png', ('yugan__yugan', 'tasma__boyinbog', 'qongiroq__qongiroq', 'egar__egar', 'namat__egar')); chiz('tuya')


def ot():
    yangi(az=50, el=6, soya=False, byust=True, exp=.22, tor=lambda P: (P[:, 2] > 1.22) & (P[:, 1] < -.28))
    hayvon(f'{S}/ot/ot.glb', f'{S}/ot/ot_jiyron.png', f'{S}/ot/anjom.glb', f'{S}/ot/anjom.png', ('yugan__yugan', 'tumor__boyinbog')); chiz('ot')


def eshak():
    yangi(az=46, el=7, soya=False, byust=True, exp=.22, tor=lambda P: (P[:, 2] > .86) & (P[:, 1] < -.24))
    hayvon(f'{S}/eshak/eshak.glb', f'{S}/eshak/eshak_kulrang.png', f'{S}/eshak/eshak_anjom.glb', f'{S}/eshak/eshak_anjom.png', ('yugan__yugan',)); chiz('eshak')


def arava():
    yangi(az=33, el=17); y = glb(f'{S}/arava/arava.glb'); m = teks_m(f'{S}/arava/arava.png', yor=2.0, rough=.7, ao=.4, aod=.2)
    for o in y:
        if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(m)
        if o.name.split('.')[0] not in ('tana', 'gildirak_L', 'gildirak_R', 'yuk_1'): o.hide_render = True
    chiz('arava')


HAMMASI = [tuya, ot, eshak, arava, qoriqchi, yolboshchi, karvonboshi, odamlar]
