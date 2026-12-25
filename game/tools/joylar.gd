extends SceneTree
## Builds every place of data/joylar.json and saves it to assets/joylar, so
## that a phone never has to weld a town itself. Run after a change of
## joylar.json, map.json, yer.bin or assets/bino:
##   godot --headless --path game -s tools/joylar.gd

const MODEL := "res://assets/bino/%s.glb"
const BLOCK := 44.0 # what stands in the same square is welded together
const ALONE := 100.0 # a model whose fine mesh is seen from farther is welded with nothing

var circles := PackedFloat32Array() # x, y, radius of every building, so that nothing grows in it
var parts := {} # model -> {material name: [mesh, surface]}
var ground := Ground.load_file()
var map: Dictionary = Karvon.load_world().map


func _initialize() -> void:
	var sum := 0
	for id: String in map.places:
		for level in Plan.all().forts.size() if Plan.all().places.get(id, {}).has("fort") else 1:
			sum += _build(id, level)
	FileAccess.open(Flora.BUILT, FileAccess.WRITE).store_buffer(circles.to_byte_array())
	print("joylar: %d ta joy, %d ming uchburchak (yaqin nusxa)" % [map.places.size(), sum / 1000])
	quit()


func _build(id: String, level: int) -> int:
	var plan := Plan.new(map, id, true, level)
	var node := Node3D.new()
	node.name = id
	var solids: Array = []
	var blocks := {}
	if plan.spec.has("fort") and level == 0: # neither in the yard nor on the way to the gate
		circles.append_array([plan.middle.x, plan.middle.y, 30.0])
		for x in [44.0, 56.0, 68.0, 80.0]:
			var on_way := plan.spot(x, 0.0)
			circles.append_array([on_way.x, on_way.y, 8.0])
	for p: Dictionary in plan.pieces:
		_fence(solids, p)
		circles.append_array([p.at.x, p.at.y, Plan.radius(p.model) + 1.0])
		var key: Variant = Vector2i(((p.at - plan.middle) / BLOCK).floor())
		if Plan.all().models[p.model][1] >= ALONE:
			key = str(p)
		blocks.get_or_add(key, []).append(p)
	var count := 0
	for key: Variant in blocks:
		for near: bool in [true, false]:
			var block := _weld(blocks[key], ground.spot(plan.middle), near)
			node.add_child(block)
			block.owner = node
			if near:
				for i in block.mesh.get_surface_count():
					count += block.mesh.surface_get_array_index_len(i) / 3
	node.set_meta("solids", solids)
	node.set_meta("made_from", fingerprint())
	var scene := PackedScene.new()
	scene.pack(node)
	var error := ResourceSaver.save(scene, Places.file(id, level), ResourceSaver.FLAG_COMPRESS)
	if error != OK:
		push_error("%s saqlanmadi: %d" % [id, error])
	node.free()
	return count


## Changes whenever the places have to be built again; tests/places.gd compares.
static func fingerprint() -> String:
	return (FileAccess.get_md5(Plan.FILE) + FileAccess.get_md5("res://data/map.json") + FileAccess.get_md5("res://data/yer.bin")).md5_text()


func _fence(solids: Array, p: Dictionary) -> void:
	var box := _size(p.model)
	var half := Vector2(box.size.z, box.size.x * p.stretch) / 2.0
	match Plan.all().models[p.model][2]:
		"yoq": # one can walk through or over it
			return
		"darvoza": # two towers and the way between them
			for hand: float in [-1.0, 1.0]:
				solids.append([p.at + Vector2.from_angle(p.way).orthogonal() * hand * 8.8, Vector2(4.6, 5.2), p.way])
			return
		"tana":
			half = Vector2(0.4, 0.4)
		"qoya":
			half *= 0.8
	solids.append([p.at, half, p.way])


func _weld(pieces: Array, home: Vector3, near: bool) -> MeshInstance3D:
	var tools := {}
	var switch := 0.0
	var middle := Vector3.ZERO
	for p: Dictionary in pieces:
		middle += (ground.spot(p.at) - home) / pieces.size()
	for p: Dictionary in pieces:
		switch = maxf(switch, Plan.all().models[p.model][1])
		var turn := Basis(Vector3.UP, p.way - PI / 2.0) * Basis.from_scale(Vector3(p.stretch, p.tall, 1))
		var at := Transform3D(turn, ground.spot(p.at) - home - middle)
		var found := _parts(p.model + ("" if near else "_uzoq"))
		for material: String in found:
			if not tools.has(material):
				tools[material] = SurfaceTool.new()
			tools[material].append_from(found[material][0], found[material][1], at)
	var mesh: ArrayMesh = null
	for material: String in tools:
		tools[material].index()
		tools[material].optimize_indices_for_cache()
		tools[material].set_material(load("res://assets/bino/%s.tres" % material))
		mesh = tools[material].commit(mesh, Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)
	var block := MeshInstance3D.new()
	block.mesh = mesh
	block.position = middle
	block.set_meta("near", near)
	block.set_meta("switch", switch)
	return block


func _parts(model: String) -> Dictionary:
	if not parts.has(model):
		var scene := (load(MODEL % model) as PackedScene).instantiate()
		var found := {}
		for piece: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
			for i in piece.mesh.get_surface_count():
				found[piece.mesh.surface_get_material(i).resource_name] = [piece.mesh, i]
		scene.free()
		parts[model] = found
	return parts[model]


func _size(model: String) -> AABB:
	var box := AABB()
	for piece: Array in _parts(model + "_uzoq").values():
		box = piece[0].get_aabb()
	return box
