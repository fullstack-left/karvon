extends SceneTree
## The baked ground and the tiles that follow the caravan (task 2.2):
## no holes in sight, no walls on the way, no place under water.

const STEP := 2.0 # metres between two checks

var bad := 0
var map: Dictionary
var ground: Ground


func _initialize() -> void:
	map = Karvon.load_world().map
	ground = Ground.load_file()
	_covers_the_map()
	_places_are_dry()
	_roads_are_smooth()
	_rivers_are_deep()
	_lands_differ()
	_pictures_match_the_land()
	_tiles_never_leave_a_hole()
	print("NATIJA: hammasi joyida" if bad == 0 else "XATO: %d ta" % bad)
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		if bad < 15:
			print("XATO: ", what)


func _covers_the_map() -> void:
	var end := ground.start + Vector2(ground.wide - 1, ground.tall - 1) * ground.step
	_check(ground.start.x <= map.edge[0] - Terrain.SIGHT and ground.start.y <= map.edge[1] - Terrain.SIGHT
			and end.x >= map.edge[2] + Terrain.SIGHT and end.y >= map.edge[3] + Terrain.SIGHT,
			"xarita chetida yer tugab qoladi")
	_check(ground.heights.size() == ground.wide * ground.tall * 2 and ground.marks.size() == ground.wide * ground.tall * 4,
			"yer.bin to'liq emas")
	# The number between two samples lies between them
	var a := ground.start + Vector2(400, 300) * ground.step
	var middle := ground.height(a + Vector2(ground.step / 2.0, 0))
	_check(is_equal_approx(middle, (ground.height(a) + ground.height(a + Vector2(ground.step, 0))) / 2.0), "balandlik o'rtachasi")


func _places_are_dry() -> void:
	for id: String in map.places:
		var pos: Vector2 = map.places[id].pos
		_check(ground.height(pos) > Ground.WATER + 0.5, "%s suv ostida" % id)
		_check(ground.slope(pos).length() < 0.15, "%s qiyalikda" % id)


func _roads_are_smooth() -> void:
	for id: String in map.roads:
		var line: PackedVector2Array = map.roads[id].line
		var seen := 0
		var wet := 0
		var count := int(map.roads[id].length / STEP)
		var steep := 0.0
		for i in count:
			var pos := Land.point(line, i * STEP)
			if ground.height(pos) < Ground.WATER:
				wet += 1
				continue
			if _river_far(pos) > 45.0: # the bank itself is steep
				steep = maxf(steep, ground.slope(pos).length())
			# The drawn trail bends a little, so look to both sides too
			var side := (Land.point(line, i * STEP + 1.0) - pos).orthogonal().normalized()
			for far in [0.0, -6.0, 6.0, -12.0, 12.0]:
				if ground.mark(pos + side * far).r > 0.5:
					seen += 1
					break
		_check(steep < 0.25, "%s: yo'l juda tik, %.2f" % [id, steep])
		_check(seen > (count - wet) * 0.93, "%s: yo'l izi uzilgan, %d%%" % [id, seen * 100 / count])
		# Only the two ferry roads may touch water, one river wide
		var limit := 90.0 if id in ["daryo_yoli", "qizilqum"] else 0.0
		_check(wet * STEP <= limit, "%s: yo'l %d metr suvda" % [id, int(wet * STEP)])


func _rivers_are_deep() -> void:
	for id: String in map.rivers:
		var line: PackedVector2Array = map.rivers[id]
		for i in int(Land.length(line) / 20.0):
			var pos := Land.point(line, i * 20.0)
			_check(ground.height(pos) < Ground.WATER - 0.5, "%s: %s da o'zan quruq" % [id, pos])


func _lands_differ() -> void:
	var sums := {}
	var counts := {}
	var green := {}
	var rng := RandomNumberGenerator.new()
	rng.seed = 1
	for i in 6000:
		var pos := Vector2(rng.randf_range(map.edge[0], map.edge[2]), rng.randf_range(map.edge[1], map.edge[3]))
		var zone: String = Land.zone(map, pos).id
		sums[zone] = sums.get(zone, 0.0) + ground.slope(pos).length()
		green[zone] = green.get(zone, 0.0) + ground.mark(pos).g
		counts[zone] = counts.get(zone, 0) + 1
	for zone: String in sums:
		sums[zone] /= counts[zone]
		green[zone] /= counts[zone]
	_check(sums.qizilqum > sums.zarafshon * 3.0, "Qizilqum tepaliklari Zarafshondan farq qilmaydi")
	_check(green.zarafshon > 0.4 and green.qizilqum < 0.15, "ko'kat noto'g'ri hududda")


## What is drawn (assets/tabiat, made by manba/tabiat/relyef.py) is what is walked on.
func _pictures_match_the_land() -> void:
	var shape: Image = load("res://assets/tabiat/yer_shakl.png").get_image()
	_check(shape.get_size() == Vector2i(ground.wide, ground.tall), "yer_shakl.png o'lchami boshqa")
	var rng := RandomNumberGenerator.new()
	rng.seed = 2
	var off := 0.0
	for i in 2000:
		var at := Vector2i(rng.randi_range(2, ground.wide - 3), rng.randi_range(2, ground.tall - 3))
		var seen := shape.get_pixelv(at)
		off += (Vector2(seen.r - 0.5, 0.5 - seen.g) * 1.6).distance_to(ground.slope(ground.start + Vector2(at) * ground.step))
	_check(off / 2000.0 < 0.02, "yer_shakl.png eskirgan (%.3f): python3 manba/tabiat/relyef.py" % (off / 2000.0))


## Walks 1 800 metres at 4 x speed and looks for the ground in every direction.
func _tiles_never_leave_a_hole() -> void:
	var terrain := Terrain.new(ground)
	root.add_child(terrain)
	var line := Land.path(map, "qum_yoli", "samarqand")
	var nodes := Performance.get_monitor(Performance.OBJECT_NODE_COUNT)
	var slowest := 0
	var gone := 0.0
	while gone < Land.length(line):
		var pos := Land.point(line, gone)
		var before := Time.get_ticks_usec()
		terrain.follow(pos)
		if gone > 0.0:
			slowest = maxi(slowest, Time.get_ticks_usec() - before)
		var from := (terrain.land.position - ground.spot(pos)).abs()
		_check(terrain.land.get_aabb().size.x / 2.0 - maxf(from.x, from.z) >= Terrain.sight(), "%s dan yer cheti ko'rinadi" % pos)
		var covered := {}
		for tile in terrain.tiles:
			covered[Vector2i((Ground.flat(tile.position) / Terrain.TILE).floor())] = true
		for way in 24:
			var there := pos + Vector2.from_angle(way * TAU / 24.0) * Terrain.SIGHT
			_check(covered.has(Vector2i((there / Terrain.TILE).floor())), "%s dan %s ko'rinmaydi" % [pos, there])
		gone += PACE_FAST / 30.0
	_check(Performance.get_monitor(Performance.OBJECT_NODE_COUNT) == nodes, "yurganda yangi tugunlar yaralyapti")
	print("1 800 m yurildi, bo'laklarni ko'chirish eng ko'pi %.1f ms" % (slowest / 1000.0))
	terrain.free()


const PACE_FAST := 40.0


func _river_far(pos: Vector2) -> float:
	var far := INF
	for id: String in map.rivers:
		far = minf(far, Land.nearest(map.rivers[id], pos).far)
	return far
