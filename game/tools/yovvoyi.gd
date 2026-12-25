extends SceneTree
## manba/yovvoyi/yasa.py bergan JSON dan o'yin uchun to'r yig'adi:
##   python3 manba/yovvoyi/yasa.py /tmp/yovvoyi
##   godot --headless --path game -s tools/yovvoyi.gd -- /tmp/yovvoyi


func _init() -> void:
	for name: String in ["jayron", "tulki"]:
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0].path_join(name + ".json")))
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		var pos := PackedVector3Array()
		var nor := PackedVector3Array()
		var ink := PackedColorArray()
		var leg := PackedVector2Array()
		var bow := PackedVector2Array()
		for i in d.pos.size() / 3:
			pos.append(Vector3(d.pos[i * 3], d.pos[i * 3 + 1], d.pos[i * 3 + 2]))
			nor.append(Vector3(d.nor[i * 3], d.nor[i * 3 + 1], d.nor[i * 3 + 2]))
			ink.append(Color(d.rang[i * 3], d.rang[i * 3 + 1], d.rang[i * 3 + 2]))
			leg.append(Vector2(d.oyoq[i * 2], d.oyoq[i * 2 + 1]))
			bow.append(Vector2(d.egil[i * 2], d.egil[i * 2 + 1]))
		a[Mesh.ARRAY_VERTEX] = pos
		a[Mesh.ARRAY_NORMAL] = nor
		a[Mesh.ARRAY_COLOR] = ink
		a[Mesh.ARRAY_TEX_UV] = leg
		a[Mesh.ARRAY_TEX_UV2] = bow
		a[Mesh.ARRAY_INDEX] = PackedInt32Array(d.tri)
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		mesh.set_meta("tana", {"son": d.son, "bel": d.bel, "tizza": d.tizza, "bosh": d.bosh})
		print(name, " ", error_string(ResourceSaver.save(mesh, "res://assets/yovvoyi/%s.res" % name, ResourceSaver.FLAG_COMPRESS)))
	quit()
