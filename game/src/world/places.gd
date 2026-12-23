class_name Places
extends Node3D
## Towns, inns, wells and ruins. A place is built while it is still behind the
## dust and taken down when it is far behind. Its buildings are welded into a
## few meshes, so a whole town costs about as many draw calls as one camel.

const FOLDER := "res://assets/bino/%s.glb"
const BUILD := 560.0 # metres: begins to be built, one block in a frame
const FORGET := 760.0
const BLOCK := 44.0 # what stands in the same square is welded together
const ALONE := 100.0 # a model whose fine mesh is seen from farther is welded with nothing
const NARROW := 1.1 # metres between a wall and a camel

static var _parts := {} # model -> {material name: [mesh, surface]}

var ground: Ground
var map: Dictionary
var built := {} # id -> Node3D
var plans := {} # id -> Plan
var solids := {} # id -> [[middle, half size, way], ...]
var _queue: Array = [] # [node, model pieces, near?], still to be welded


func _init(land: Ground, world_map: Dictionary) -> void:
	ground = land
	map = world_map


func follow(pos: Vector2, at_once := false) -> void:
	for id: String in Plan.all().places:
		if not map.places.has(id):
			continue
		var far := pos.distance_to(map.places[id].pos)
		if far < BUILD and not built.has(id):
			_found(id)
		elif far > FORGET and built.has(id):
			_queue = _queue.filter(func(job: Array) -> bool: return job[0] != built[id])
			built[id].queue_free()
			built.erase(id)
			solids.erase(id)
			plans.erase(id)
	while not _queue.is_empty():
		_weld(_queue.pop_front())
		if not at_once:
			break


## Is there a wall here?
func solid(pos: Vector2) -> bool:
	for id: String in solids:
		if pos.distance_to(map.places[id].pos) > 190.0:
			continue
		for box: Array in solids[id]:
			var p: Vector2 = (pos - box[0]).rotated(-box[2])
			if absf(p.x) < box[1].x + NARROW and absf(p.y) < box[1].y + NARROW:
				return true
	return false


# --- building ---------------------------------------------------------------

func _found(id: String) -> void:
	var plan := Plan.new(map, id)
	plans[id] = plan
	var node := Node3D.new()
	node.name = id
	node.position = ground.spot(plan.middle)
	add_child(node)
	built[id] = node
	solids[id] = []
	var blocks := {}
	for p: Dictionary in plan.pieces:
		var box := _size(p.model)
		_fence(id, p, box)
		var key: Variant = Vector2i(((p.at - plan.middle) / BLOCK).floor())
		if Plan.all().models[p.model][1] >= ALONE:
			key = str(p)
		if not blocks.has(key):
			blocks[key] = []
		blocks[key].append(p)
	for key: Variant in blocks:
		_queue.append([node, blocks[key], true])
		_queue.append([node, blocks[key], false])


func _fence(id: String, p: Dictionary, box: AABB) -> void:
	var kind: Array = Plan.all().models[p.model]
	var half := Vector2(box.size.z, box.size.x * p.stretch) / 2.0
	match kind[2]:
		"yoq": # one can walk through or over it
			return
		"darvoza": # two towers and the way between them
			for hand: float in [-1.0, 1.0]:
				solids[id].append([p.at + Vector2.from_angle(p.way).orthogonal() * hand * 8.8, Vector2(4.6, 5.2), p.way])
			return
		"tana":
			half = Vector2(0.4, 0.4)
		"qoya":
			half *= 0.8
	solids[id].append([p.at, half, p.way])


func _weld(job: Array) -> void:
	var node: Node3D = job[0]
	var near: bool = job[2]
	var tools := {}
	var switch := 0.0
	var sum := Vector3.ZERO
	for p: Dictionary in job[1]:
		sum += ground.spot(p.at) - node.position
	var middle: Vector3 = sum / job[1].size()
	for p: Dictionary in job[1]:
		switch = maxf(switch, Plan.all().models[p.model][1])
		var turn := Basis(Vector3.UP, p.way - PI / 2.0) * Basis.from_scale(Vector3(p.stretch, 1, 1))
		var at := Transform3D(turn, ground.spot(p.at) - node.position - middle)
		var parts := parts_of(p.model + ("" if near else "_uzoq"))
		for material: String in parts:
			if not tools.has(material):
				tools[material] = SurfaceTool.new()
			tools[material].append_from(parts[material][0], parts[material][1], at)
	var mesh: ArrayMesh = null
	for material: String in tools:
		tools[material].set_material(load("res://assets/bino/%s.tres" % material))
		mesh = tools[material].commit(mesh)
	var block := MeshInstance3D.new()
	block.mesh = mesh
	block.position = middle
	switch *= float(Quality.of("fine"))
	if near:
		block.visibility_range_end = switch
		block.visibility_range_end_margin = 4.0
		block.cast_shadow = Quality.cast()
	else:
		block.visibility_range_begin = switch
		block.visibility_range_begin_margin = 4.0
		block.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.add_child(block)


static func parts_of(model: String) -> Dictionary:
	if not _parts.has(model):
		var scene := (load(FOLDER % model) as PackedScene).instantiate()
		var found := {}
		for piece: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
			for i in piece.mesh.get_surface_count():
				found[piece.mesh.surface_get_material(i).resource_name] = [piece.mesh, i]
		scene.free()
		_parts[model] = found
	return _parts[model]


static func _size(model: String) -> AABB:
	var box := AABB()
	var parts := parts_of(model + "_uzoq")
	for material: String in parts:
		box = parts[material][0].get_aabb()
	return box
