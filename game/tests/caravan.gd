extends SceneTree
## The camels behind the leader (task 2.5): in line, apart from each other,
## on the ground, standing when he stands.

const TICK := 1.0 / 30.0

var bad := 0


func _initialize() -> void:
	var map: Dictionary = Karvon.load_world().map
	var ground := Ground.load_file()
	var rider := Rider.new(ground, map.edge)
	rider.gallop = false
	var train := Caravan.new(ground, rider.model)
	root.add_child(rider)
	root.add_child(train)
	rider.put(Vector2(-700, 900), 1.0)
	train.size_up(19, 8)
	train.gather(rider.place, rider.heading)
	_check(train.camels.size() == 19 and train.lead.visible, "karvon to'liq emas")
	var spent := 0
	var least := INF
	var most := 0.0
	var jump := 0.0
	for i in int(120.0 / TICK):
		# Bends, a full circle and stops among the dunes of Qizilqum
		var t := i * TICK
		rider.steer = Vector2.from_angle(1.0 + sin(t * 0.21) * 1.6 + (t * 0.35 if t > 60.0 else 0.0)) * (0.0 if fmod(t, 40.0) > 34.0 else 0.7)
		rider.step(TICK)
		var before := train.places.duplicate()
		var start := Time.get_ticks_usec()
		train.step(TICK, rider.place, rider.speed, rider.position + Vector3(6, 4, 6))
		spent += Time.get_ticks_usec() - start
		for c in train.camels.size():
			var ahead := rider.place if c == 0 else train.places[c - 1]
			var far := train.places[c].distance_to(ahead)
			least = minf(least, far)
			most = maxf(most, far)
			jump = maxf(jump, before[c].distance_to(train.places[c]))
			_check(absf(train.camels[c].position.y - ground.height(train.places[c])) < 0.01, "tuya yerdan uzildi")
	_check(least > 3.2, "tuyalar bir-biriga kirib ketdi: %.1f m" % least)
	_check(most < Caravan.ROPE + 0.1, "karvon uzildi: %.1f m" % most)
	_check(jump < 0.35, "tuya sakradi: %.2f m" % jump)
	rider.steer = Vector2.ZERO
	for i in 90:
		rider.step(TICK)
		train.step(TICK, rider.place, rider.speed, rider.position)
	_check(train.camels.all(func(c: Camel) -> bool: return c.speed < 0.1 and c._clip == "turish"), "karvon to'xtamadi")
	train.rest(true)
	for i in 200:
		train.step(TICK, rider.place, 0.0, rider.position)
	_check(train.camels[3].player.current_animation == "yotish", "tuya cho'kmadi: " + train.camels[3].player.current_animation)
	train.size_up(3, 3)
	_check(train.camels.size() == 3, "karvon kichraymadi")
	print("20 tuya bir kadrda %.2f ms" % (spent / 1000.0 / (120.0 / TICK)))
	print("NATIJA: hammasi joyida" if bad == 0 else "XATO: %d ta" % bad)
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		if bad < 15:
			print("XATO: ", what)
