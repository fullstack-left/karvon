extends SceneTree
# godot -s es.gd -- chiqish_prefiks kadr...   kadr = "kamera|narsa|narsa..."   narsa = tur:kalit=qiymat:...
# tur: eshak, ot, tuya, arava, arava_kichik. kalitlar: k klip, t 0..1, r rang, n nusxa, x z siljish, a anjom (+ bilan), o odam (orindiqda), y yuk (+ bilan), ky kiyim klipi
var w: Node3D; var tx := {}
func _init() -> void: run()
func mat(path: String) -> StandardMaterial3D:
	if tx.has(path): return tx[path]
	var im := Image.load_from_file(path); im.generate_mipmaps(); var mt := StandardMaterial3D.new(); mt.albedo_texture = ImageTexture.create_from_image(im); mt.roughness = 1.0; mt.specular_mode = BaseMaterial3D.SPECULAR_DISABLED; mt.diffuse_mode = BaseMaterial3D.DIFFUSE_LAMBERT_WRAP; tx[path] = mt; return mt
func man(at: Node3D, who: String, clip: String, t: float) -> void:
	var p: Node3D = load("res://o/%s.glb" % who).instantiate(); at.add_child(p)
	var mt := mat("res://o/%s.png" % who)
	for m in p.find_children("*", "MeshInstance3D", true, false): m.material_override = mt
	var ap: AnimationPlayer = p.find_child("AnimationPlayer", true, false)
	if ap == null: ap = AnimationPlayer.new(); p.add_child(ap)
	var src: Node = load("res://o/harakatlar.glb").instantiate(); var sp: AnimationPlayer = src.find_child("AnimationPlayer", true, false)
	ap.add_animation_library("h", sp.get_animation_library("")); ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	ap.play("h/" + clip); ap.seek(ap.get_animation("h/" + clip).length * t, true); ap.advance(0); src.free()
func thing(spec: String) -> void:
	var p := spec.split(":"); var d := {"k": "turish", "t": "0", "r": "", "n": "yaqin", "x": "0", "z": "0", "a": "", "o": "", "y": "", "ko": "minish_turish", "b": "0", "h": ""}
	for i in range(1, p.size()): var q := p[i].split("="); d[q[0]] = q[1]
	if p[0] == "odam": var h := Node3D.new(); w.add_child(h); h.position = Vector3(float(d.x), 0, float(d.z)); h.rotation_degrees.y = float(d.b); man(h, d.o, d.ko, .2); return
	var t: Node3D = load("res://m/%s.glb" % p[0]).instantiate(); w.add_child(t); t.position = Vector3(float(d.x), 0, float(d.z)); t.rotation_degrees.y = float(d.b)
	if p[0].begins_with("arava"):
		for m in t.find_children("*", "MeshInstance3D", true, false):
			m.material_override = mat("res://m/arava.png"); var nm := str(m.name)
			if d.n == "uzoq": m.visible = nm == "arava_uzoq" or (nm == "yuk_uzoq" and d.y != "")
			else: m.visible = not nm.ends_with("uzoq") and (not nm.begins_with("yuk") or nm.trim_prefix("yuk_") in d.y.split("+"))
			if nm.begins_with("gildirak"): m.rotation.x = float(d.t) * TAU
		if d.o != "": man(t.find_child("orindiq", true, false), d.o, d.ko, .3)
		if d.h != "" and d.n != "uzoq":            # xomutni oldinroq qo'yilgan hayvonning 'egar' suyagiga ulash
			var sk0: Skeleton3D = w.find_children("*", "Skeleton3D", true, false)[int(d.h)]; var ba := BoneAttachment3D.new(); sk0.add_child(ba); ba.bone_name = "egar"; var x: Node3D = t.find_child("xomut__egar", true, false); x.get_parent().remove_child(x); x.owner = null; ba.add_child(x); x.transform = Transform3D.IDENTITY
		return
	var ap: AnimationPlayer = t.find_child("AnimationPlayer", true, false); var sk: Skeleton3D = t.find_children("*", "Skeleton3D", true, false)[0]; ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	if d.r == "": d.r = {"eshak": "kulrang", "ot": "jiyron", "tuya": "oddiy"}[p[0]]
	for m in t.find_children("*", "MeshInstance3D", true, false): m.material_override = mat("res://m/%s_%s.png" % [p[0], d.r]); m.visible = m.name == p[0] + "_" + d.n
	if d.a != "":
		var g := {"eshak": "eshak_anjom", "ot": "anjom", "tuya": "yuk"}; var y: Node3D = load("res://m/%s.glb" % g[p[0]]).instantiate(); var want: Array = Array(d.a.split("+"))
		for c in y.get_children():
			var q := str(c.name).split("__")
			if want[0] != "hammasi" and not q[0] in want: continue
			var ba := BoneAttachment3D.new(); sk.add_child(ba); ba.bone_name = q[1]; y.remove_child(c); c.owner = null; ba.add_child(c); c.transform = Transform3D.IDENTITY; c.material_override = mat("res://m/%s.png" % g[p[0]])
		y.free()
	if d.o != "": var ba := BoneAttachment3D.new(); sk.add_child(ba); ba.bone_name = "orindiq"; man(ba, d.o, d.ko, .3)
	var L: float = ap.get_animation(d.k).length; ap.play(d.k); ap.seek(minf(L * float(d.t), L - .0001), true); ap.advance(0)
func run() -> void:
	var cams: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://es.json")); var a := OS.get_cmdline_user_args()
	var env := WorldEnvironment.new(); var e := Environment.new(); e.background_mode = Environment.BG_COLOR; e.background_color = Color(.66,.76,.86); e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color(.72,.78,.88); e.ambient_light_energy = .42; env.environment = e; root.add_child(env)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-48, 55, 0); sun.light_energy = .80; sun.light_color = Color(1,.95,.86); sun.shadow_enabled = true; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; sun.directional_shadow_max_distance = 30; root.add_child(sun)
	var g := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(60,60); var gm := StandardMaterial3D.new(); gm.albedo_color = Color(.72,.62,.46); pm.material = gm; g.mesh = pm; root.add_child(g)
	var cam := Camera3D.new(); root.add_child(cam); cam.current = true
	for n in range(1, a.size()):
		w = Node3D.new(); root.add_child(w); var k := a[n].split("|")
		for i in range(1, k.size()): thing(k[i])
		var c: Array = cams[k[0]]; cam.fov = c[2]; cam.look_at_from_position(Vector3(c[0][0],c[0][1],c[0][2]), Vector3(c[1][0],c[1][1],c[1][2]))
		await process_frame; await process_frame; await process_frame
		var W: int = c[3]; root.get_texture().get_image().get_region(Rect2i(640 - W / 2, 0, W, 720)).save_png("%s_%02d.png" % [a[0], n - 1]); w.free()
	quit()
