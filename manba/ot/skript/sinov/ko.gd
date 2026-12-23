extends SceneTree
# godot -s ko.gd -- chiqish_prefiks kadr1 kadr2 ...   kadr = klip:vaqt(0..1):kamera[:rang[:nusxa[:odam[:anjom]]]]
# odam: "-" yoki karvonboshi, qaroqchi...; anjom: "-" yoki "oddiy", "boy"
var cams := {}; var w: Node3D
func _init() -> void: run()
func put_man(sk: Skeleton3D, who: String, clip: String, t: float) -> void:
	var ba := BoneAttachment3D.new(); sk.add_child(ba); ba.bone_name = "orindiq"
	var p: Node3D = load("res://o/%s.glb" % who).instantiate(); ba.add_child(p)
	if FileAccess.file_exists("res://o/%s.png" % who):               # odam rangi alohida faylda
		var mt := mat("res://o/%s.png" % who); mt.diffuse_mode = BaseMaterial3D.DIFFUSE_BURLEY
		for m in p.find_children("*", "MeshInstance3D", true, false): m.material_override = mt
	var ap: AnimationPlayer = p.find_child("AnimationPlayer", true, false)
	if ap == null: ap = AnimationPlayer.new(); p.add_child(ap)
	var src: Node = load("res://o/harakatlar.glb").instantiate(); var sp: AnimationPlayer = src.find_child("AnimationPlayer", true, false)
	for l in sp.get_animation_library_list(): if ap.has_animation_library("h"): pass
	ap.add_animation_library("h", sp.get_animation_library("")); ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	ap.play("h/" + clip); ap.seek(ap.get_animation("h/" + clip).length * t, true); ap.advance(0); src.free()
func mat(path: String) -> StandardMaterial3D:
	var im := Image.load_from_file(path); im.generate_mipmaps(); var mt := StandardMaterial3D.new(); mt.albedo_texture = ImageTexture.create_from_image(im); mt.roughness = 1.0; mt.specular_mode = BaseMaterial3D.SPECULAR_DISABLED; mt.diffuse_mode = BaseMaterial3D.DIFFUSE_LAMBERT_WRAP; return mt
func put_gear(sk: Skeleton3D, kind: String, mounted: bool) -> void:
	var y: Node3D = load("res://m/anjom.glb").instantiate(); var mt := mat("res://m/anjom%s.png" % ("_boy" if kind == "boy" else ""))
	for c in y.get_children():
		var q := str(c.name).split("__")
		if q[0] == "tumor" and kind != "boy": continue
		if q[0] == ("egar_bosh" if mounted else "egar"): continue
		var ba := BoneAttachment3D.new(); sk.add_child(ba); ba.bone_name = q[1]; y.remove_child(c); c.owner = null; ba.add_child(c); c.transform = Transform3D.IDENTITY; c.material_override = mt
func run() -> void:
	cams = JSON.parse_string(FileAccess.get_file_as_string("res://kam.json")); var a := OS.get_cmdline_user_args(); w = Node3D.new(); root.add_child(w)
	var env := WorldEnvironment.new(); var e := Environment.new(); e.background_mode = Environment.BG_COLOR; e.background_color = Color(.66,.76,.86); e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color(.72,.78,.88); e.ambient_light_energy = .42; env.environment = e; w.add_child(env)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-48, float(OS.get_environment("SUN")) if OS.get_environment("SUN") != "" else 55.0, 0); sun.light_energy = .80; sun.light_color = Color(1,.95,.86); sun.shadow_enabled = true; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; sun.directional_shadow_max_distance = 25; w.add_child(sun)
	var g := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(60,60); var gm := StandardMaterial3D.new(); gm.albedo_color = Color(.72,.62,.46); pm.material = gm; g.mesh = pm; w.add_child(g)
	for i in range(-12, 13):
		var l := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(20,.002,.02); var lm := StandardMaterial3D.new(); lm.albedo_color = Color(.55,.46,.33); b.material = lm; l.mesh = b; l.position.z = i * .5; w.add_child(l)
	var cam := Camera3D.new(); w.add_child(cam); cam.current = true; var tx := {}
	for n in range(1, a.size()):
		var k := a[n].split(":"); var get_ := func(i: int, d: String) -> String: return k[i] if k.size() > i and k[i] != "" else d
		var t: Node3D = load("res://m/ot.glb").instantiate(); w.add_child(t)
		var ap: AnimationPlayer = t.find_child("AnimationPlayer", true, false); var sk: Skeleton3D = t.find_children("*", "Skeleton3D", true, false)[0]; ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		var col: String = get_.call(3, "jiyron")
		if not tx.has(col):
			tx[col] = mat("res://m/ot_%s.png" % col)
		for m in t.find_children("*", "MeshInstance3D", true, false): m.material_override = tx[col]; m.visible = m.name == "ot_" + get_.call(4, "yaqin")
		if get_.call(6, "-") != "-": put_gear(sk, k[6], get_.call(5, "-") != "-")
		if get_.call(5, "-") != "-": put_man(sk, k[5], "minish_turish" if k[0] in ["turish", "hurkish"] else "minish_yurish", float(k[1]) * .5)
		if OS.get_environment("TUYA") != "": 
			var c2: Node3D = load("res://m/tuya.glb").instantiate(); c2.position = Vector3(-1.75, 0, 0) if k[2] != "juftyon" else Vector3(0, 0, -2.75); w.add_child(c2); for m in c2.find_children("*", "MeshInstance3D", true, false): m.visible = m.name == "tuya_yaqin"
		ap.play(k[0]); ap.seek(minf(ap.get_animation(k[0]).length * float(k[1]), ap.get_animation(k[0]).length - .0001), true); ap.advance(0)
		var c: Array = cams[k[2]]; cam.fov = c[2]; cam.look_at_from_position(Vector3(c[0][0],c[0][1],c[0][2]), Vector3(c[1][0],c[1][1],c[1][2]))
		await process_frame; await process_frame; await process_frame
		root.get_texture().get_image().get_region(Rect2i(230, 0, 820, 720) if c.size() < 4 else Rect2i(c[3][0], c[3][1], c[3][2], c[3][3])).save_png("%s_%02d.png" % [a[0], n - 1]); t.free()
		for x in w.get_children(): if x.name.begins_with("tuya"): x.free()
	quit()
