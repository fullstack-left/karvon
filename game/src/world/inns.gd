class_name Inns
extends Node3D
## Inns the player has built, each on its own plot outside the gate. Only the
## one that can be seen stands in the world. What a level looks like is written
## in data/sahna.json: "mulk_0" (an empty plot) to "mulk_3".

const NEAR := 210.0 # metres from the leader: it is there
const RINGS := [168.0, 184.0, 200.0, 216.0, 152.0]
const CLEAR := 27.0 # nothing else stands so close
const ASIDE := 34.0 # and no road runs so close

var world: World
var yard: Scenery
var owned := {} # city -> level, told when the caravan rides out
var _shown := "" # city and level of `yard`
var _plots := {} # city -> [place, way the front looks]


func _init(land: World) -> void:
	world = land


## The plot: level, free, beside a road but not on it. Always the same one.
func plot(city: String) -> Array:
	if _plots.has(city):
		return _plots[city]
	var map := world.places.map
	var middle: Vector2 = map.places[city].pos
	world.places.follow(middle, true)
	var best := [middle + Vector2(0, 180), 0.0]
	var least := INF
	for r: float in RINGS:
		for i in 48:
			var at := middle + Vector2.from_angle(TAU * i / 48.0) * r
			var bad := _bad(map, city, at)
			if bad < least:
				least = bad
				best = [at, _front(map, at)]
	_plots[city] = best
	return best


func _bad(map: Dictionary, city: String, at: Vector2) -> float:
	var sum := 0.0
	for box: Array in world.places.solids.get(city, []):
		sum += maxf(0.0, CLEAR + box[1].length() - at.distance_to(box[0])) * 4.0
	for r: String in map.roads:
		var far: float = Land.nearest(map.roads[r].line, at).far
		sum += maxf(0.0, ASIDE - far) * 5.0
		if city in map.roads[r].ends:
			sum += clampf(far - 60.0, 0.0, 200.0) * 0.12
	for river: String in map.rivers:
		sum += maxf(0.0, 70.0 - Land.nearest(map.rivers[river], at).far) * 6.0
	for id: String in map.places:
		if id != city:
			sum += maxf(0.0, 90.0 - at.distance_to(map.places[id].pos)) * 5.0
	var here := world.ground.height(at)
	for i in 6:
		sum += absf(world.ground.height(at + Vector2.from_angle(TAU * i / 6.0) * 16.0) - here) * 6.0
	return sum + (40.0 if here < 0.2 else 0.0)


## The front looks at the nearest road.
func _front(map: Dictionary, at: Vector2) -> float:
	var near := {"far": INF}
	for r: String in map.roads:
		var n := Land.nearest(map.roads[r].line, at)
		if n.far < near.far:
			near = n
			near.spot = Land.point(map.roads[r].line, n.along)
	return (near.spot - at).angle()


## Stands the inn of this city as it is now; level 0 is the empty plot.
func show_yard(city: String, level: int) -> void:
	var name := "%s_%d" % [city, level]
	if name == _shown:
		return
	drop()
	_shown = name
	var p := plot(city)
	# Seen from the front: whoever comes stands before the gate and looks at it
	yard = Scenery.new(world, p[0] + Vector2.from_angle(p[1]) * 30.0, p[1] + PI)
	add_child(yard)
	world.terrain.scatter.flora.keep_clear(p[0] + Vector2.from_angle(p[1]) * 14.0, 40.0)
	yard.fill(Scenery.book()["mulk_%d" % level])


func drop() -> void:
	if yard:
		yard.queue_free()
		yard = null
	_shown = ""


## While riding: the inn of a town comes with the town.
func know(k: Karvon) -> void:
	owned.clear()
	for city: String in k.inns:
		if city != World.HOME_TOWN and Estate.inn_level(k, city) > 0:
			owned[city] = Estate.inn_level(k, city)


func _follow(pos: Vector2) -> void:
	for city: String in owned:
		if pos.distance_to(world.places.map.places[city].pos) < NEAR + 200.0:
			show_yard(city, owned[city])
			return
	drop()


func step(delta: float, eye: Vector3) -> void:
	if world.riding:
		_follow(world.rider.place)
	if yard:
		yard.step(delta, eye)
