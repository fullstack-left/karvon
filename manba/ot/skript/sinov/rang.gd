extends SceneTree
# godot -s rang.gd -- r.bin chiqish  rang.png:ko'rinish ...   o'yindagi material bilan
var cams := {}
func _init() -> void: run()
func run() -> void:
	cams = load("res://xom.gd").new().cams if false else JSON.parse_string(FileAccess.get_file_as_string("res://kam.json"))
	var a := OS.get_cmdline_user_args(); var w := Node3D.new(); root.add_child(w)
	var env := WorldEnvironment.new(); var e := Environment.new(); e.background_mode = Environment.BG_COLOR; e.background_color = Color(.66,.76,.86); e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color(.72,.78,.88); e.ambient_light_energy = .42; env.environment = e; w.add_child(env)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-48, 55, 0); sun.light_energy = .80; sun.light_color = Color(1,.95,.86); sun.shadow_enabled = true; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; sun.directional_shadow_max_distance = 25; w.add_child(sun)
	var fa := FileAccess.open(a[0], FileAccess.READ); var nv := fa.get_32()
	var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = fa.get_buffer(nv * 12).to_vector3_array(); arr[Mesh.ARRAY_NORMAL] = fa.get_buffer(nv * 12).to_vector3_array(); arr[Mesh.ARRAY_TEX_UV] = fa.get_buffer(nv * 8).to_vector2_array()
	var am := ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr); var m := MeshInstance3D.new(); m.mesh = am; w.add_child(m)
	var g := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(60,60); var gm := StandardMaterial3D.new(); gm.albedo_color = Color(.72,.62,.46); pm.material = gm; g.mesh = pm; w.add_child(g)
	var cam := Camera3D.new(); w.add_child(cam); cam.current = true
	for i in range(2, a.size()):
		var q := a[i].split(":"); var im := Image.load_from_file(q[0]); im.generate_mipmaps(); var mt := StandardMaterial3D.new(); mt.albedo_texture = ImageTexture.create_from_image(im); mt.roughness = 1.0; mt.specular_mode = BaseMaterial3D.SPECULAR_DISABLED; mt.diffuse_mode = BaseMaterial3D.DIFFUSE_LAMBERT_WRAP; m.material_override = mt
		var c: Array = cams[q[1]]; cam.fov = c[2]; cam.look_at_from_position(Vector3(c[0][0],c[0][1],c[0][2]), Vector3(c[1][0],c[1][1],c[1][2]))
		await process_frame; await process_frame; await process_frame
		root.get_texture().get_image().get_region(Rect2i(230, 0, 820, 720)).save_png("%s_%d.png" % [a[1], i - 2])
	quit()
