class_name Plan
extends RefCounted
## Turns data/joylar.json into a list of buildings with their places. Walls
## and gates follow the roads of the map; houses fill the room that is left.
## A piece is {model, at: map position, way: where its front looks, stretch, tall}.
## A fort of the player's own ("fort") has one plan for every step it has grown.

const FILE := "res://data/joylar.json"
const GATE := 64.0 # from the middle of a town to a gate, just outside Journey.GATE
const PART := 20.0 # length of one piece of wall
const DOOR := 28.0 # and of a gate
const LANE := 7.0 # from every gate to the square: half its width

static var _all: Dictionary

var map: Dictionary
var id := ""
var middle := Vector2.ZERO
var way := 0.0 # the x axis of the plan, on the map
var pieces: Array = []
var gates: Array = [] # directions
var sides: Array = [] # [normal, distance, has a gate], anticlockwise
var spec: Dictionary
var _rng := RandomNumberGenerator.new()


static func all() -> Dictionary:
	if _all.is_empty():
		_all = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	return _all


## `whole`: with walls and houses, as tools/joylar.gd needs it. The game itself
## only asks where the stalls, the caravan and the camera stand.
func _init(world_map: Dictionary, place: String, whole := true, level := 0) -> void:
	map = world_map
	id = place
	spec = all().places.get(place, {})
	middle = map.places[place].pos
	_rng.seed = hash(place)
	way = deg_to_rad(spec.get("way", 0.0))
	for p: Array in spec.get("pieces", []) if not spec.has("fort") else all().forts[level]:
		_add(p[0], spot(p[1], p[2]), way + deg_to_rad(p[3]), p[4] if p.size() > 4 else 1.0, p[5] if p.size() > 5 else 1.0)
	if not whole:
		return
	if spec.has("wall"):
		_ring()
	if spec.has("houses"):
		_houses()
	if spec.has("suburb"):
		_suburb()


## A point of the plan on the map.
func spot(x: float, y: float) -> Vector2:
	return middle + Vector2(x, y).rotated(way)


func _add(model: String, at: Vector2, front: float, stretch := 1.0, tall := 1.0) -> void:
	pieces.append({"model": model, "at": at, "way": front, "stretch": stretch, "tall": tall})


static func radius(model: String) -> float:
	return all().models[model][0]


# --- walls ------------------------------------------------------------------

func _ring() -> void:
	gates = roads(map, id)
	var normals := gates.duplicate()
	normals.sort()
	var full: Array = []
	for i in normals.size():
		var a: float = normals[i]
		var gap := fposmod(normals[(i + 1) % normals.size()] - a, TAU)
		if gap < 0.001:
			gap = TAU
		full.append([a, GATE, true])
		var more := ceili(gap / deg_to_rad(80.0)) - 1
		for j in more:
			full.append([a + gap * (j + 1) / (more + 1), float(spec.wall.far), false])
	sides = full
	var kit: String = spec.wall.kit
	for i in sides.size():
		var n: float = sides[i][0]
		var face := Vector2.from_angle(n)
		var along := face.orthogonal() # clockwise by a quarter: to the right, seen from inside
		var from := (corner(i - 1) - middle).dot(along)
		var to := (corner(i) - middle).dot(along)
		if from > to:
			var swap := from
			from = to
			to = swap
		var base: Vector2 = middle + face * sides[i][1]
		if sides[i][2]:
			_add(kit + "_darvoza", base, n)
			_wall(kit, base, along, n, from, -DOOR / 2.0)
			_wall(kit, base, along, n, DOOR / 2.0, to)
		else:
			_wall(kit, base, along, n, from, to)
		_add(kit + "_burji", corner(i), n)


func _wall(kit: String, base: Vector2, along: Vector2, n: float, from: float, to: float) -> void:
	var long := to - from
	if long < 2.0:
		return
	var count := maxi(1, roundi(long / PART))
	for i in count:
		var model := kit + ("_devori" if count > 1 and i % 2 == 0 else "_devori_tekis")
		_add(model, base + along * (from + long * (i + 0.5) / count), n, long / count / PART)


## Where side `i` meets the next one.
func corner(i: int) -> Vector2:
	var a: Array = sides[posmod(i, sides.size())]
	var b: Array = sides[posmod(i + 1, sides.size())]
	var na := Vector2.from_angle(a[0])
	var nb := Vector2.from_angle(b[0])
	var det := na.cross(nb)
	return middle + Vector2(a[1] * nb.y - b[1] * na.y, b[1] * na.x - a[1] * nb.x) / det


func inside(pos: Vector2, margin: float) -> bool:
	for s: Array in sides:
		if (pos - middle).dot(Vector2.from_angle(s[0])) > s[1] - margin:
			return false
	return true


## The directions in which roads leave a place.
static func roads(world_map: Dictionary, place: String) -> Array:
	var list: Array = []
	for road: String in world_map.roads:
		var via: Array = world_map.roads[road].via
		for i in via.size():
			if via[i] is String and via[i] == place:
				for j: int in [i - 1, i + 1]:
					if j >= 0 and j < via.size():
						var next: Vector2 = world_map.places[via[j]].pos if via[j] is String else Vector2(via[j][0], via[j][1])
						var out: float = (next - world_map.places[place].pos).angle()
						if not list.any(func(a: float) -> bool: return absf(angle_difference(a, out)) < 0.2): # two roads through one gate
							list.append(out)
	return list


# --- houses -----------------------------------------------------------------

func _houses() -> void:
	var kinds: Array = spec.houses.models
	for ring: float in [11.0, 25.0, 39.0, 53.0]:
		for i in sides.size():
			var n: float = sides[i][0]
			var face := Vector2.from_angle(n)
			var a := corner(i - 1)
			var b := corner(i)
			var long := a.distance_to(b)
			var steps := int(long / 6.0)
			for j in steps:
				var at := a.lerp(b, (j + 0.5) / steps) - face * ring + Vector2(_rng.randf_range(-1, 1), _rng.randf_range(-1, 1))
				var kind: String = kinds[_rng.randi() % kinds.size()]
				if inside(at, radius(kind) + 3.0) and _free(at, radius(kind) * 0.82):
					_add(kind, at, n + PI + (_rng.randi() % 3 - 1) * PI / 2.0 + _rng.randf_range(-0.06, 0.06))


## Not on the square, not on a lane, not in another building.
func _free(at: Vector2, size: float) -> bool:
	if at.distance_to(spot(spec.square[0], spec.square[1])) < float(spec.square[2]) + size:
		return false
	for g: float in gates:
		var end := middle + Vector2.from_angle(g) * 180.0
		if Geometry2D.get_closest_point_to_segment(at, middle, end).distance_to(at) < LANE + size:
			return false
	for p: Dictionary in pieces:
		if at.distance_to(p.at) < size + radius(p.model) * 0.86:
			return false
	return true


## The next place on the map keeps its yard clear.
func _others_far(at: Vector2) -> bool:
	return map.places.keys().all(func(other: String) -> bool: return other == id or at.distance_to(map.places[other].pos) > 56.0)


## Gardens and houses along the roads outside the gates.
func _suburb() -> void:
	for g: float in gates:
		var out := Vector2.from_angle(g)
		for i in int(spec.suburb.count):
			for hand: float in [-1.0, 1.0]:
				var kind: String = spec.suburb.models[_rng.randi() % spec.suburb.models.size()]
				var at := middle + out * (GATE + 26.0 + i * 13.0 + _rng.randf_range(-3, 3)) \
						+ out.orthogonal() * hand * (15.0 + _rng.randf_range(0, 16))
				if not inside(at, -14.0) and _others_far(at) and _free(at, radius(kind) * 0.9):
					_add(kind, at, g - hand * PI / 2.0 + PI + _rng.randf_range(-0.15, 0.15))
