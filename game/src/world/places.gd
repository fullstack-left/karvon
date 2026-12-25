class_name Places
extends Node3D
## Towns, inns, wells and ruins, ready made by tools/joylar.gd: the buildings
## of a place are welded into a few meshes and wait in assets/joylar. Here they
## are only read (in another thread, while the place is still behind the dust),
## stood on the ground and dropped again when they are far behind.

const FILE := "res://assets/joylar/%s.scn"
const BUILD := 560.0 # metres: begins to be read
const FORGET := 760.0
const NARROW := 1.1 # metres between a wall and a camel

var ground: Ground
var map: Dictionary
var built := {} # id -> Node3D
var solids := {} # id -> [[middle, half size, way], ...]
var grown := {} # id -> how far a fort of one's own has grown, see raise()
var _coming := {} # id -> true: being read
var _looked := Vector2.INF # from where it looked last


func _init(land: Ground, world_map: Dictionary) -> void:
	ground = land
	map = world_map


func follow(pos: Vector2, at_once := false) -> void:
	if not at_once and _coming.is_empty() and pos.distance_squared_to(_looked) < 9.0:
		return
	_looked = pos
	for id: String in map.places:
		var far := pos.distance_to(map.places[id].pos)
		if far < BUILD and not built.has(id):
			_read(id, at_once)
		elif far > FORGET and built.has(id):
			built[id].queue_free()
			built.erase(id)
			solids.erase(id)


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


static func file(id: String, level := 0) -> String:
	return FILE % (id if level == 0 else "%s_%d" % [id, level])


## The fort at this place has grown (or a new game has begun).
func raise(id: String, level: int) -> void:
	if int(grown.get(id, 0)) == level:
		return
	grown[id] = level
	_coming.erase(id)
	if built.has(id):
		built[id].queue_free()
		built.erase(id)
		solids.erase(id)
		_read(id, true)


func _read(id: String, at_once: bool) -> void:
	var path := file(id, int(grown.get(id, 0)))
	if DisplayServer.get_name() == "headless": # its renderer breaks when a mesh is made in another thread
		_stand(id, load(path))
		return
	if not _coming.has(id):
		if ResourceLoader.load_threaded_request(path) != OK:
			return
		_coming[id] = true
	if at_once or ResourceLoader.load_threaded_get_status(path) != ResourceLoader.THREAD_LOAD_IN_PROGRESS:
		_coming.erase(id)
		_stand(id, ResourceLoader.load_threaded_get(path))


func _stand(id: String, scene: PackedScene) -> void:
	var node: Node3D = scene.instantiate()
	node.position = ground.spot(map.places[id].pos)
	for block: MeshInstance3D in node.get_children():
		var switch: float = block.get_meta("switch") * float(Quality.of("fine"))
		block.set("visibility_range_end" if block.get_meta("near") else "visibility_range_begin", switch)
		block.set("visibility_range_end_margin" if block.get_meta("near") else "visibility_range_begin_margin", 4.0)
		block.cast_shadow = Quality.cast() if block.get_meta("near") else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	built[id] = node
	solids[id] = node.get_meta("solids")
