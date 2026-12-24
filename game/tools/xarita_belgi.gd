extends SceneTree
## Paints the small pictures of the map (assets/ui/xarita) from the buildings
## of the game itself. Needs a real renderer:
##   xvfb-run -a godot --path game --rendering-driver opengl3 --rendering-method gl_compatibility -s tools/xarita_belgi.gd

const SIZE := 1024
const OUT := 256
## picture -> [[model, east, south, turn in degrees], ...]
const PICTURES := {
	"samarqand": [["madrasa_ulugbek", 0, 0, 180], ["terak", -27, 13, 0], ["terak", 29, 9, 40], ["tut", 24, 19, 0]],
	"buxoro": [["minora_kalon", 9, -6, 0], ["gumbaz_toq", -7, 3, 0], ["terak", 17, 7, 0]],
	"xiva": [["xiva_darvoza", 0, 0, 0], ["xiva_burji", -17, 0, 0], ["xiva_burji", 17, 0, 0], ["maqbara_moviy", 10, -18, 0]],
	"shahrisabz": [["oqsaroy", 0, 0, 0], ["terak", 17, 14, 0], ["tut", -12, 15, 0], ["terak", 21, 11, 50]],
	"toshkent": [["maqbara_qirra", 0, 0, 0], ["terak", -11, 5, 0], ["terak", -14, 1, 40], ["terak", 11, 6, 0], ["terak", 15, 3, 60]],
	"qoqon": [["qala_darvoza", 0, 0, 0], ["xaroba_1", -19, 3, 30], ["uy_1", 17, 4, 0], ["tut", 10, 12, 0], ["chodir", -9, 12, 20]],
	"rabot": [["rabot_karmana", 0, 0, 0]],
	"dabusiya": [["rabot_dabusiya", 0, 0, 0]],
	"hazorasp": [["rabot_hazorasp", 0, 0, 0]],
	"saroy": [["karvonsaroy", 0, 0, 0]],
	"malik": [["peshtoq_raboti_malik", 0, 0, 0]],
	"rasadxona": [["rasadxona", 0, 0, 0]],
	"minora": [["minora_vobkent", 0, 0, 0], ["uy_2", -11, 5, 0], ["tut", 8, 5, 0]],
	"qala": [["qala_xorazm", 0, 0, 0]],
	"qala_past": [["qala_xorazm_past", 0, 0, 0]],
	"xaroba": [["xaroba_1", 0, 0, 0], ["xaroba_3", 8, 4, 40]],
	"quduq": [["quduq", 0, 0, 25], ["tut", 5.5, -4, 0]],
	"sardoba": [["sardoba", 0, 0, 0]],
	"ovul": [["otov", 0, 0, 0], ["otov", 7.5, -3, 40], ["otov", -6.5, -4, 0]],
	"qishloq": [["uy_1", -8, 0, 0], ["uy_3", 9, -3, 0], ["tut", 1, 7, 0], ["terak", -1, -8, 0]],
	"kema": [["kema", 0, 0, 35]],
	"qoya": [["qoya_1", -5, 0, 0], ["qoya_2", 9, 3, 60]],
	"chodir": [["qoya_2", -5, -6, 0], ["chodir", 2, 3, 20]],
	"bog": [["tut", 0, 0, 0], ["tut", 8, 3, 60], ["terak", -8, -2, 0], ["terak", 13, -4, 0], ["tut", -5, 7, 120]],
}


func _initialize() -> void:
	var view := SubViewport.new()
	view.size = Vector2i(SIZE, SIZE)
	view.transparent_bg = true
	view.own_world_3d = true
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_CLEAR_COLOR
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color(0.78, 0.80, 0.92)
	world.environment.ambient_light_energy = 0.55
	view.add_child(world)
	var sun := DirectionalLight3D.new() # from the north-west, as on the map
	sun.rotation_degrees = Vector3(-42, -52, 0)
	sun.light_color = Color(1.0, 0.93, 0.80)
	sun.light_energy = 1.15
	view.add_child(sun)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.far = 600.0
	view.add_child(camera)
	DirAccess.make_dir_recursive_absolute("res://assets/ui/xarita")
	for picture: String in PICTURES:
		var group := Node3D.new()
		view.add_child(group)
		var box := AABB()
		for p: Array in PICTURES[picture]:
			var piece: Node3D = load("res://assets/bino/%s.glb" % p[0]).instantiate()
			piece.position = Vector3(p[1], 0, p[2])
			piece.rotation_degrees.y = p[3]
			group.add_child(piece)
			for mesh: MeshInstance3D in piece.find_children("*", "MeshInstance3D", true, false):
				for i in mesh.mesh.get_surface_count():
					mesh.set_surface_override_material(i, load("res://assets/bino/%s.tres" % mesh.mesh.surface_get_material(i).resource_name))
				var here := (piece.transform * _to_root(mesh, piece)) * mesh.get_aabb()
				box = here if box.size == Vector3.ZERO else box.merge(here)
		var middle := box.get_center()
		var turn := Basis(Vector3.UP, deg_to_rad(-24)) * Basis(Vector3.RIGHT, deg_to_rad(-27))
		var most := 0.0
		for i in 8:
			var corner := turn.inverse() * (box.get_endpoint(i) - middle)
			most = maxf(most, maxf(absf(corner.x), absf(corner.y)))
		camera.size = most * 2.0
		camera.transform = Transform3D(turn, middle + turn * Vector3(0, 0, 250))
		for i in 4:
			await process_frame
		_save(view.get_texture().get_image(), picture)
		group.free()
	quit()


func _to_root(node: Node3D, top: Node3D) -> Transform3D:
	var t := Transform3D.IDENTITY
	while node != top:
		t = node.transform * t
		node = node.get_parent()
	return t


## Cut to what is painted, square, with a little air.
func _save(image: Image, picture: String) -> void:
	image.convert(Image.FORMAT_RGBA8)
	var used := image.get_used_rect()
	var side := int(maxi(used.size.x, used.size.y) * 1.06)
	var out := Image.create_empty(side, side, false, Image.FORMAT_RGBA8)
	out.blit_rect(image, used, Vector2i((side - used.size.x) / 2, side - used.size.y - int(side * 0.02)))
	out.fix_alpha_edges()
	out.resize(OUT, OUT, Image.INTERPOLATE_LANCZOS)
	out.save_png("res://assets/ui/xarita/%s.png" % picture)
	print("KADR ", picture, " ", used.size)
