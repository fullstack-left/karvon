extends SceneTree
## The first two minutes without a hand on the phone: the caravan still finds
## the star, the riders come and go, Oqbosh is let go and Samarqand follows.
## Skipping it at any moment ends in the same place.
##   godot --headless --path game -s tests/prologue.gd

var bad := 0
var game: Game


func _initialize() -> void:
	Save.erase()
	game = load("res://scenes/main.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await _watch(-1.0)
	for moment: float in [0.5, 9.0, 22.0, 33.0, 44.0, 52.0]:
		await _watch(moment)
	Engine.time_scale = 1.0
	Save.erase()
	print("NATIJA: hammasi joyida" if bad == 0 else "XATO: %d ta" % bad)
	game.free()
	await create_timer(0.4).timeout
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		print("XATO: ", what)


## Plays it through, or presses "skip" after `leave` seconds.
func _watch(leave: float) -> void:
	game.menu()
	await process_frame
	game.begin_story()
	var intro := game.intro
	var name := "oxirigacha" if leave < 0.0 else "%.1f soniyada o'tkazildi" % leave
	var seen_riders := false
	var seen_man := false
	var began := intro.world.rider.place
	while game.intro != null:
		Engine.time_scale = 20.0
		await process_frame
		if not is_instance_valid(intro):
			break
		seen_riders = seen_riders or not intro._riders.is_empty()
		seen_man = seen_man or intro._man != null
		if intro._press != null and intro._man != null: # the only button nobody presses for the player
			intro._pressed = true
		if leave >= 0.0 and intro._time > leave:
			intro.skipped = true
		if intro._time > 200.0:
			_check(false, name + ": muqaddima tugamayapti")
			return
	if leave < 0.0:
		_check(seen_riders and seen_man, "otliqlar yoki Rustam ko'rinmadi")
		_check(game.world.rider.place.distance_to(began) > 150.0, "karvon deyarli yurmadi")
	for i in 10:
		await process_frame
	_check(game.k != null and game.k.state == Karvon.State.TOWN and game.k.city == "samarqand", name + ": Samarqand boshlanmadi")
	_check(not game.windows.is_empty(), name + ": oyna ochilmadi")
	var w := game.world
	_check(w.storm.left == 0.0 and w.storm.strength < 0.1, name + ": bo'ron qoldi")
	_check(is_equal_approx(w.rig.rest, CameraRig.PITCH) and is_equal_approx(w.rig.beside, CameraRig.ASIDE) and not w.rider.gallop, name + ": kamera yoki yurish avvalgidek emas")
	_check(not game.touch.pilot.is_valid(), name + ": karvon o'zi ketyapti")
	var riders := w.caravan.riders
	_check(riders.size() > 0 and riders[0].who == "sanjar", name + ": Oqboshda Sanjar emas")
	for i in 900: # the picture opens and the layer goes
		await process_frame
		if not is_instance_valid(intro):
			break
	_check(not is_instance_valid(intro), name + ": qatlam yopilmadi")
