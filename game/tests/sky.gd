extends SceneTree
## Day, night and storm (task 2.6): the sun rises in the east, the stars show
## the north, the dust hides the end of the world.

var bad := 0


func _initialize() -> void:
	_sun()
	_north()
	_colors()
	_storm()
	print("NATIJA: hammasi joyida" if bad == 0 else "XATO: %d ta" % bad)
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		if bad < 15:
			print("XATO: ", what)


func _sun() -> void:
	var clock := Clock.new()
	var calls := []
	clock.dusk.connect(func(day: int) -> void: calls.append("kech%d" % day))
	clock.dawn.connect(func(day: int) -> void: calls.append("tong%d" % day))
	clock.time = 0.0
	_check(clock.sun().x > 0.9 and absf(clock.sun().y) < 0.02, "quyosh sharqdan chiqmadi")
	clock.time = Clock.LIGHT / 2.0
	_check(clock.sun().y > 0.8 and clock.sun().z > 0.2, "tushda quyosh janubda emas")
	clock.time = Clock.LIGHT
	_check(clock.sun().x < -0.9 and absf(clock.sun().y) < 0.02, "quyosh g'arbga botmadi")
	clock.time = 0.0
	var last := clock.sun()
	for i in 240 * 10 + 2:
		clock.step(0.1)
		_check(clock.sun().distance_to(last) < 0.03, "quyosh sakradi: %.1f" % clock.time)
		last = clock.sun()
	_check(calls == ["kech1", "tong2", "kech2", "tong3"], "kun hisobi: %s" % [calls])


func _north() -> void:
	var named: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/stars.json")).named
	var star := func(id: String) -> Vector3: return Vector3(named[id][0], named[id][1], named[id][2])
	var clock := Clock.new()
	var seen := 0
	for i in 21:
		clock.time = 80.0 + i * 2.0
		var sky := clock.stars()
		var pole: Vector3 = sky * star.call("temirqoziq")
		var north := Vector2(pole.x, -pole.z)
		_check(absf(north.angle_to(Vector2(0, 1))) < deg_to_rad(6.0), "Temirqoziq shimolda emas")
		_check(absf(rad_to_deg(asin(pole.y)) - 39.8) < 4.5, "Temirqoziq balandligi")
		# Merak -> Dubhe, five times on: the rule of quest 2.2
		var merak: Vector3 = star.call("merak")
		var dubhe: Vector3 = star.call("dubhe")
		var axis := merak.cross(dubhe).normalized()
		var aim := dubhe.rotated(axis, merak.angle_to(dubhe) * 5.0)
		_check(aim.angle_to(star.call("temirqoziq")) < deg_to_rad(5.0), "cho'mich Temirqoziqni ko'rsatmadi")
		if (sky * dubhe).y > 0.3 and (sky * star.call("benetnash")).y > 0.3:
			seen += 1
	_check(seen >= 18, "Yetti qaroqchi tunning %d/21 qismida ko'rinadi" % seen)


func _colors() -> void:
	var last := Heaven.colors(-1.0)
	for i in 400:
		var now := Heaven.colors(-1.0 + i / 200.0)
		for k in [0, 1, 2, 4]:
			var a: Color = now[k]
			var b: Color = last[k]
			_check(absf(a.r - b.r) + absf(a.g - b.g) + absf(a.b - b.b) < 0.08, "rang sakradi")
		last = now
	_check(Heaven.colors(-0.3)[1].get_luminance() < 0.16, "tun yorug'")


func _storm() -> void:
	var clock := Clock.new()
	var heaven := Heaven.new(clock)
	var storm := Storm.new()
	root.add_child(heaven)
	root.add_child(storm)
	storm.blow(40.0)
	var most := 0.0
	for i in 600:
		storm.step(0.1, Vector3.ZERO, Color.WHITE)
		heaven.storm = storm.strength
		clock.step(0.1)
		heaven.update(Vector3.ZERO)
		most = maxf(most, storm.strength)
		_check(heaven.env.fog_light_color.is_equal_approx(heaven.env.background_color), "chang va ufq rangi har xil")
		_check(heaven.env.fog_depth_end < Terrain.SIGHT, "yer cheti ko'rinib qoladi")
		if storm.strength == 1.0:
			_check(heaven.env.fog_depth_end < 50.0, "bo'ronda uzoq ko'rinadi")
	_check(most == 1.0 and storm.strength == 0.0, "bo'ron tugamadi")
	heaven.free()
	storm.free()
