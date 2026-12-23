extends SceneTree
## Riding, the camera and the one-thumb controls (task 2.3), without a screen.

const TICK := 1.0 / 30.0

var bad := 0
var map: Dictionary
var ground: Ground


func _initialize() -> void:
	map = Karvon.load_world().map
	ground = Ground.load_file()
	_paces()
	_closed_ground()
	_camera_stays_above()
	await _one_thumb()
	print("NATIJA: hammasi joyida" if bad == 0 else "XATO: %d ta" % bad)
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		if bad < 15:
			print("XATO: ", what)


func _rider(pos: Vector2, way := 0.0) -> Rider:
	var r := Rider.new(ground, map.edge)
	r.put(pos, way)
	return r


## A day of walking on the road is 600 metres in 120 seconds.
func _paces() -> void:
	var line := Land.path(map, "qum_yoli", "samarqand")
	for pace: Array in [[0.6, 600.0], [1.0, 1200.0]]:
		var r := _rider(Land.point(line, 200.0), PI)
		var gone := 0.0
		for i in int(120.0 / TICK):
			var near := Land.nearest(line, r.place)
			r.steer = (Land.point(line, near.along + 15.0) - r.place).normalized() * pace[0]
			var before := r.place
			r.step(TICK)
			gone += before.distance_to(r.place)
		_check(absf(gone - pace[1]) < pace[1] * 0.12, "2 daqiqada %d m, kutilgani %d" % [gone, pace[1]])
		r.free()


func _closed_ground() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	var frame := Rect2(map.edge[0], map.edge[1], map.edge[2] - map.edge[0], map.edge[3] - map.edge[1])
	for i in 60:
		# Straight at the river, from both banks and at every angle
		var river: PackedVector2Array = map.rivers[["zarafshon", "amudaryo"][i % 2]]
		var goal := Land.point(river, rng.randf_range(60.0, Land.length(river) - 60.0))
		var r := _rider(goal + Vector2.from_angle(rng.randf() * TAU) * 90.0)
		if ground.height(r.place) > Ground.WATER and frame.has_point(r.place):
			var deepest := INF
			for k in int(25.0 / TICK):
				r.steer = (goal - r.place).normalized()
				r.step(TICK)
				deepest = minf(deepest, ground.height(r.place))
			_check(deepest > Ground.WATER - 0.6, "daryoga kirib ketdi: %s, %.1f m" % [r.place, deepest])
			r.steer = -r.steer
			var stuck := r.place
			for k in int(4.0 / TICK):
				r.step(TICK)
			_check(r.place.distance_to(stuck) > 8.0, "qirg'oqda qotib qoldi: %s" % r.place)
		r.free()
	for way in 16:
		var r := _rider(Vector2(-100, 1200) if way % 2 else Vector2(1000, -900))
		r.steer = Vector2.from_angle(way * TAU / 16.0)
		for k in int(300.0 / TICK):
			r.step(TICK)
		_check(frame.has_point(r.place), "xaritadan chiqib ketdi: %s" % r.place)
		r.free()


func _camera_stays_above() -> void:
	var r := _rider(Vector2(-700, 900), 1.0)
	var rig := CameraRig.new(r)
	root.add_child(r)
	root.add_child(rig)
	rig.reset()
	var jump := 0.0
	var last := rig.camera.position
	for i in int(180.0 / TICK):
		r.steer = Vector2.from_angle(sin(i * TICK * 0.13) * 3.0)
		if i % 400 < 60:
			rig.drag(Vector2(9, 14 if i % 800 < 400 else -14), 1280)
		r.step(TICK)
		rig.step(TICK)
		var spot := rig.camera.position
		_check(spot.y > ground.height(Ground.flat(spot)) + 0.3, "kamera qum ichida: %s" % spot)
		if i % 400 >= 60:
			jump = maxf(jump, spot.distance_to(last))
		last = spot
	_check(jump < 3.0, "kamera sakradi: %.1f m" % jump)
	# With a still finger it comes back behind the rider
	rig.yaw = r.heading + 2.0
	r.steer = Vector2.from_angle(r.heading) * 0.6
	for i in int(7.0 / TICK):
		r.step(TICK)
		rig.step(TICK)
	_check(absf(angle_difference(rig.yaw, r.heading)) < 0.1, "kamera orqaga qaytmadi")
	rig.free()
	r.free()


func _one_thumb() -> void:
	var main := World.new(map)
	root.add_child(main)
	var glass := Touch.new(main.rider, main.rig)
	root.add_child(glass)
	main.rider.gallop = true
	await process_frame
	var touch := glass
	var rider: Rider = main.rider
	var thumb := Vector2(200, 520)
	_finger(0, thumb, true)
	_slide(0, thumb + Vector2(0, -50))
	touch._process(0)
	_check(rider.steer.dot(Vector2.from_angle(main.rig.yaw)) > 0.5, "joystik oldinga yurgizmadi")
	_slide(0, thumb + Vector2(90, 0))
	touch._process(0)
	_check(rider.steer.normalized().dot(Vector2.from_angle(main.rig.yaw - PI / 2)) > 0.95, "joystik o'ngga burmadi")
	_check(rider.steer.length() >= Rider.RUN_FROM, "oxirigacha surilganda chopmadi")
	_slide(0, thumb + Vector2(0, -160))
	_finger(0, thumb + Vector2(0, -160), false)
	touch._process(0)
	_check(touch.locked and rider.steer.length() > 0.5, "joystik qulflanmadi")
	var yaw: float = main.rig.yaw
	_finger(0, Vector2(900, 300), true)
	_slide(0, Vector2(800, 300), Vector2(-100, 0))
	_check(absf(angle_difference(yaw, main.rig.yaw)) > 0.3, "kamera burilmadi")
	_check(touch.locked, "kamera burilganda karvon to'xtab qoldi")
	_finger(0, Vector2(800, 300), false)
	_finger(0, thumb, true)
	_finger(0, thumb, false)
	touch._process(0)
	_check(rider.steer == Vector2.ZERO, "bosganda to'xtamadi")
	glass.free()
	main.free()


func _finger(index: int, at: Vector2, down: bool) -> void:
	var event := InputEventScreenTouch.new()
	event.index = index
	event.position = at
	event.pressed = down
	root.push_input(event, true) # already in design pixels


func _slide(index: int, at: Vector2, by := Vector2.ZERO) -> void:
	var event := InputEventScreenDrag.new()
	event.index = index
	event.position = at
	event.relative = by
	root.push_input(event, true) # already in design pixels
