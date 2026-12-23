extends SceneTree
# godot -s xom.gd -- kirish.bin chiqish_prefiks ko'rinish1 ko'rinish2 ...   (loydan haykal ko'rinishi)
var cams := {
 "yon": [Vector3(9,1.15,.25), Vector3(0,1.08,.25), 15.5], "uch": [Vector3(6.0,2.0,6.6), Vector3(0,1.08,.25), 15.5], "old": [Vector3(0,1.25,9.5), Vector3(0,1.08,0), 14.5], "orqa": [Vector3(0,1.4,-9.0), Vector3(0,1.08,0), 14.5],
 "uchorqa": [Vector3(5.4,2.6,-6.6), Vector3(0,1.05,0), 15.5], "tepa": [Vector3(.01,9.5,.2), Vector3(0,1.0,.2), 15.0], "bosh": [Vector3(3.0,1.95,1.15), Vector3(0,1.82,1.12), 14.0], "bosh3": [Vector3(1.6,2.1,3.6), Vector3(0,1.82,1.12), 13.0], "boshold": [Vector3(0,1.6,4.2), Vector3(0,1.82,1.1), 14.0],
 "oldoyoq": [Vector3(2.6,.55,1.6), Vector3(.1,.45,.45), 24.0], "orqaoyoq": [Vector3(2.6,.55,-1.6), Vector3(.1,.45,-.65), 24.0], "oldoyoqyon": [Vector3(4,.5,.45), Vector3(0,.5,.45), 17.0], "orqaoyoqyon": [Vector3(4,.5,-.6), Vector3(0,.5,-.6), 17.0]}
func _init() -> void: run()
func run() -> void:
	var a := OS.get_cmdline_user_args(); var w := Node3D.new(); root.add_child(w)
	var env := WorldEnvironment.new(); var e := Environment.new(); e.background_mode = Environment.BG_COLOR; e.background_color = Color(.55,.60,.66); e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color(.7,.78,.9); e.ambient_light_energy = .30; env.environment = e; w.add_child(env)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-52, 62, 0); sun.light_energy = .85; w.add_child(sun)
	var s2 := DirectionalLight3D.new(); s2.rotation_degrees = Vector3(-15, 160, 0); s2.light_energy = .25; w.add_child(s2)
	var fa := FileAccess.open(a[0], FileAccess.READ); var nv := fa.get_32(); var ni := fa.get_32()
	var p := fa.get_buffer(nv * 12).to_vector3_array(); var n := fa.get_buffer(nv * 12).to_vector3_array(); var ix := fa.get_buffer(ni * 4).to_int32_array()
	var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = p; arr[Mesh.ARRAY_NORMAL] = n; arr[Mesh.ARRAY_INDEX] = ix
	var am := ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var mt := StandardMaterial3D.new(); mt.albedo_color = Color(.72,.62,.54); mt.roughness = .7
	if OS.get_environment("SIM") != "": 
		am = ArrayMesh.new(); var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_smooth_group(-1)
		for i in ix: st.add_vertex(p[i])
		st.generate_normals(); st.commit(am)
	var m := MeshInstance3D.new(); m.mesh = am; m.material_override = mt; w.add_child(m)
	var g := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(30,30); var gm := StandardMaterial3D.new(); gm.albedo_color = Color(.5,.5,.5); pm.material = gm; g.mesh = pm; w.add_child(g)
	var cam := Camera3D.new(); w.add_child(cam); cam.current = true
	for i in range(2, a.size()):
		var c: Array = cams[a[i]]; cam.fov = c[2]; cam.look_at_from_position(c[0], c[1], Vector3(0,0,1) if a[i] == "tepa" else Vector3.UP)
		await process_frame; await process_frame; await process_frame
		var img := root.get_texture().get_image(); img.get_region(Rect2i(230, 0, 820, 720)).save_png("%s_%s.png" % [a[1], a[i]])
	quit()
