extends SceneTree
# godot ... -s k.gd -- sahna.json : {"sun":0.5,"az":30,"ground":true,"items":[[glb,x,z,rotdeg,(y)]],"shots":[{"out":..,"from":[],"to":[],"fov":60,"w":..,"h":..}]}
const TIMES := [
	[0.00, Color(0.220, 0.300, 0.480), Color(0.860, 0.500, 0.310), Color(1.00, 0.52, 0.28), 0.25, Color(0.56, 0.52, 0.66), 0.38],
	[0.16, Color(0.310, 0.470, 0.660), Color(0.900, 0.700, 0.490), Color(1.00, 0.76, 0.50), 1.05, Color(0.68, 0.68, 0.84), 0.40],
	[0.45, Color(0.330, 0.540, 0.740), Color(0.890, 0.780, 0.610), Color(1.00, 0.90, 0.74), 1.25, Color(0.74, 0.76, 0.90), 0.40],
	[1.00, Color(0.290, 0.520, 0.760), Color(0.870, 0.800, 0.680), Color(1.00, 0.95, 0.86), 1.15, Color(0.76, 0.80, 0.92), 0.44]]
var S: Dictionary
var cam := Camera3D.new()
var dome := MeshInstance3D.new()
var kesh := {}
func h(x: float, z: float) -> float:
	return (sin(x * 0.07) * cos(z * 0.05) * 0.35 + sin(x * 0.21 + z * 0.17) * 0.12) if S.get("ground", true) else 0.0
func _initialize() -> void:
	S = JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0]))
	var y: float = S.get("sun", 0.5)
	var i := 1
	while i < 3 and y > TIMES[i][0]: i += 1
	var a: Array = TIMES[i - 1]
	var b: Array = TIMES[i]
	var t := clampf((y - a[0]) / (b[0] - a[0]), 0, 1)
	var c := range(1, 7).map(func(k): return lerp(a[k], b[k], t))
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = c[1]
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = c[4]
	env.ambient_light_energy = c[5]
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.fog_enabled = S.get("fog", true)
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_light_color = c[1]
	env.fog_depth_begin = 40.0
	env.fog_depth_end = 330.0
	env.fog_depth_curve = 1.0
	env.fog_sky_affect = 0.0
	var we := WorldEnvironment.new()
	we.environment = env
	root.add_child(we)
	var az: float = deg_to_rad(S.get("az", 35.0))
	var sun := Vector3(sin(az) * sqrt(1 - y * y), y, -cos(az) * sqrt(1 - y * y))
	var L := DirectionalLight3D.new()
	L.light_color = c[2]
	L.light_energy = c[3]
	root.add_child(L)
	L.look_at_from_position(Vector3.ZERO, -sun, Vector3.UP)
	var ball := SphereMesh.new()
	ball.radius = 380; ball.height = 760; ball.radial_segments = 32; ball.rings = 24; ball.flip_faces = true
	var dm := ShaderMaterial.new()
	dm.shader = load("res://dome.gdshader")
	dm.set_shader_parameter("top", c[0]); dm.set_shader_parameter("dust", c[1]); dm.set_shader_parameter("sun", sun); dm.set_shader_parameter("glow", c[2])
	ball.material = dm
	dome.mesh = ball
	root.add_child(dome)
	_yer()
	root.add_child(cam)
	cam.far = 500; cam.near = 0.1
	for q: Array in S.get("items", []):
		if not kesh.has(q[0]):
			var d := GLTFDocument.new()
			var st := GLTFState.new()
			var e := d.append_from_file("res://glb/%s.glb" % q[0], st)
			if e != OK: push_error("glb " + q[0]); continue
			var n := d.generate_scene(st)
			kesh[q[0]] = n
			for m in n.find_children("*", "MeshInstance3D", true, false):
				for k in m.mesh.get_surface_count():
					var mm: StandardMaterial3D = m.mesh.surface_get_material(k)
					if S.get("mat", false): print(q[0], " ", mm.resource_name, " vc=", mm.vertex_color_use_as_albedo, " srgb=", mm.vertex_color_is_srgb, " cull=", mm.cull_mode, " tex=", mm.albedo_texture)
					if mm.albedo_texture and not mm.albedo_texture.get_image().has_mipmaps():
						var im: Image = mm.albedo_texture.get_image()
						im.generate_mipmaps()
						mm.albedo_texture = ImageTexture.create_from_image(im)
					mm.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
					mm.vertex_color_use_as_albedo = true
					mm.vertex_color_is_srgb = true
					mm.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
					if q[0] == "olov": mm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		var n: Node3D = kesh[q[0]].duplicate()
		root.add_child(n)
		n.position = Vector3(q[1], (q[4] if q.size() > 4 else h(q[1], q[2])), q[2])
		n.rotation.y = deg_to_rad(q[3])
		if q.size() > 5: n.scale = Vector3.ONE * q[5]
	for q: Array in S.get("lights", []):
		var o := OmniLight3D.new()
		o.position = Vector3(q[0], q[1] + h(q[0], q[2]), q[2]); o.light_color = Color(q[3], q[4], q[5]); o.light_energy = q[6]; o.omni_range = q[7]
		root.add_child(o)
	_shots()
func _yer() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var nz := FastNoiseLite.new(); nz.frequency = 0.03
	var nz2 := FastNoiseLite.new(); nz2.frequency = 0.25
	var N := 160
	var D := 5.0
	for j in N + 1:
		for i in N + 1:
			var x := (i - N / 2.0) * D
			var z := (j - N / 2.0) * D
			var k := 1.0 + 0.16 * nz.get_noise_2d(x, z) + 0.10 * nz2.get_noise_2d(x, z)
			st.set_color(Color(0.80 * k, 0.60 * k, 0.40 * k))
			st.set_normal(Vector3(0, 1, 0))
			st.add_vertex(Vector3(x, h(x, z), z))
	for j in N:
		for i in N:
			var q := j * (N + 1) + i
			for w in [q, q + 1, q + N + 2, q, q + N + 2, q + N + 1]: st.add_index(w)
	st.generate_normals()
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	var mt := StandardMaterial3D.new()
	mt.vertex_color_use_as_albedo = true
	mt.roughness = 1.0
	mt.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
	m.material_override = mt
	root.add_child(m)
func _shots() -> void:
	for s: Dictionary in S.shots:
		var sz := Vector2i(s.get("w", 1280), s.get("h", 720))
		root.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
		root.size = sz
		await process_frame
		cam.fov = s.get("fov", 60.0)
		cam.current = true
		var f := Vector3(s.from[0], s.from[1], s.from[2])
		cam.look_at_from_position(f, Vector3(s.to[0], s.to[1], s.to[2]), Vector3.UP)
		dome.position = f
		await process_frame
		await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(s.out)
		if S.get("stat", false):
			print(s.out, " uchb=", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " chaqiriq=", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	quit()
