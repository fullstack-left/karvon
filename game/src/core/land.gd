class_name Land
extends RefCounted
## The map as numbers: where things are, how long a way is, what land a point
## lies in. The 3D scenes and the headless bots ask the same functions.
## 1 unit = 1 metre, x to the east, y to the north, Buxoro at (0, 0).


## Turns the lists of data/map.json into vectors, once, right after loading.
static func prepare(map: Dictionary) -> Dictionary:
	for id: String in map.places:
		map.places[id].pos = _vector(map.places[id].at)
	for id: String in map.roads:
		var road: Dictionary = map.roads[id]
		var line := PackedVector2Array()
		for stop: Variant in road.via:
			line.append(map.places[stop].pos if stop is String else _vector(stop))
		road.line = line
		road.length = length(line)
		road.ends = [road.via[0], road.via[-1]]
	for id: String in map.rivers:
		var line := PackedVector2Array()
		for p: Array in map.rivers[id]:
			line.append(_vector(p))
		map.rivers[id] = line
	return map


## The way from one end of a road to the other, led through extra places.
static func path(map: Dictionary, road: String, from: String, through: Array = []) -> PackedVector2Array:
	var line: PackedVector2Array = map.roads[road].line.duplicate()
	if map.roads[road].ends[0] != from:
		line.reverse()
	for id: String in through:
		var pos: Vector2 = map.places[id].pos
		var best := 1
		var least := INF
		for i in range(1, line.size()):
			var more := line[i - 1].distance_to(pos) + pos.distance_to(line[i]) - line[i - 1].distance_to(line[i])
			if more < least:
				least = more
				best = i
		line.insert(best, pos)
	return line


## The road that ends in `town` and lies nearest to `pos`.
static func road_to(map: Dictionary, town: String, pos: Vector2) -> String:
	var best := ""
	var least := INF
	for id: String in map.roads:
		var far: float = nearest(map.roads[id].line, pos).far
		if town in map.roads[id].ends and far < least:
			least = far
			best = id
	return best


static func length(line: PackedVector2Array) -> float:
	var sum := 0.0
	for i in range(1, line.size()):
		sum += line[i - 1].distance_to(line[i])
	return sum


static func point(line: PackedVector2Array, gone: float) -> Vector2:
	for i in range(1, line.size()):
		var step := line[i - 1].distance_to(line[i])
		if gone <= step:
			return line[i - 1].lerp(line[i], gone / step)
		gone -= step
	return line[-1]


## Towns on the shortest way from one to another, the last one included; the
## way may only lead through `towns`. Empty if there is none.
static func route(map: Dictionary, from: String, to: String, towns: Array) -> Array[String]:
	var ways := [[from]]
	var seen := {from: true}
	while not ways.is_empty():
		var way: Array = ways.pop_front()
		if way[-1] == to:
			var out: Array[String] = []
			out.assign(way.slice(1))
			return out
		for road: String in map.roads:
			var ends: Array = map.roads[road].ends
			for i in 2:
				if ends[i] == way[-1] and ends[1 - i] in towns and not seen.has(ends[1 - i]):
					seen[ends[1 - i]] = true
					ways.append(way + [ends[1 - i]])
	return []


## How far `pos` is from the way, and how many metres along it that is.
static func nearest(line: PackedVector2Array, pos: Vector2) -> Dictionary:
	var best := {"far": INF, "along": 0.0}
	var before := 0.0
	for i in range(1, line.size()):
		var spot := Geometry2D.get_closest_point_to_segment(pos, line[i - 1], line[i])
		var far := spot.distance_to(pos)
		if far < best.far:
			best = {"far": far, "along": before + line[i - 1].distance_to(spot)}
		before += line[i - 1].distance_to(line[i])
	return best


## Places the caravan passes on this way, in order: [{place, along}].
static func stops(map: Dictionary, line: PackedVector2Array) -> Array:
	var list := []
	for id: String in map.places:
		var near := nearest(line, map.places[id].pos)
		if near.far <= map.reach:
			list.append({"place": id, "along": near.along})
	list.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.along < b.along)
	return list


## The land a point lies in: the first rule in data/map.json that fits.
static func zone(map: Dictionary, pos: Vector2) -> Dictionary:
	for z: Dictionary in map.zones:
		match z.rule:
			"town":
				for id: String in map.places:
					if "sh" in map.places[id].type and pos.distance_to(map.places[id].pos) <= z.reach:
						return z
			"road":
				if nearest(map.roads[z.road].line, pos).far <= z.reach:
					return z
			"west":
				if pos.x < _river_x(map.rivers[z.river], pos.y):
					return z
			"box":
				if pos.x > z.x[0] and pos.x <= z.x[1] and pos.y > z.y[0] and pos.y <= z.y[1]:
					return z
	return map.zones[-1]


## The chapter that opens this land: 1 is the Zarafshon oasis, 2 the desert and
## the Amudaryo beyond Buxoro, 3 the land of the old forts.
static func region(map: Dictionary, pos: Vector2) -> int:
	var z := zone(map, pos)
	if z.rule != "town":
		return int(z.region)
	var best := INF
	var r := 1
	for id: String in map.places:
		if "sh" in map.places[id].type and pos.distance_to(map.places[id].pos) < best:
			best = pos.distance_to(map.places[id].pos)
			r = int(map.places[id].region)
	return r


## The rivers in the data run from south to north, so one y has one x.
static func _river_x(line: PackedVector2Array, y: float) -> float:
	for i in range(1, line.size()):
		if y <= line[i].y:
			return lerpf(line[i - 1].x, line[i].x, clampf((y - line[i - 1].y) / (line[i].y - line[i - 1].y), 0.0, 1.0))
	return line[-1].x


static func _vector(pair: Array) -> Vector2:
	return Vector2(pair[0], pair[1])
