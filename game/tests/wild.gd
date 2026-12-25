extends SceneTree
## Gazelles and the fox: they come only where they belong, run from the caravan
## and not into the river, are gone afterwards and told about once.
##   godot --headless --path game -s tests/wild.gd

var bad := 0


func _initialize() -> void:
	Save.erase()
	var game: Game = load("res://scenes/main.tscn").instantiate()
	game.data.risk.max = 0.0
	game.data.risk.min = 0.0
	game.data.events.per_day = 0.0
	root.add_child(game)
	await process_frame
	var seen := {}
	for trip: Array in [["qizilqum", "buxoro"], ["shoh_yoli", "samarqand"]]:
		game.new_game(5)
		await process_frame
		game._drop_windows()
		game._forget_jobs()
		var k := game.k
		k.flags.region = 2
		k.city = trip[1]
		k.money = 9000
		k.water = k.water_room()
		game.ride_out(trip[0])
		var wild := game.world.wild
		var line := Land.path(k.world.map, trip[0], trip[1])
		var herds := 0
		var fastest := 0.0
		for i in 9000:
			if k.state != Karvon.State.ROAD:
				break
			if not game.windows.is_empty():
				game.windows[-1].back()
				await process_frame
				continue
			var before := wild.kind
			var near := Land.nearest(line, game.world.rider.place)
			game.world.rider.steer = (Land.point(line, near.along + 25.0) - game.world.rider.place).normalized() * 0.6
			game.world._process(0.1)
			game._process(0.0)
			if wild.kind != "" and before == "":
				herds += 1
				var zone: String = Land.zone(k.world.map, game.world.rider.place).id
				_check(wild.kind != "jayron" or zone in Wild.KINDS.jayron.zones, "jayron %s da" % zone)
				seen[wild.kind] = true
			for a: Dictionary in wild.herd:
				fastest = maxf(fastest, a.speed)
				_check(game.world.ground.height(a.at) > Ground.WATER - 0.8, "%s suvga kirdi: %s" % [wild.kind, a.at])
			if bad > 5:
				break
		print("  %s: %d marta uchradi, eng tezi %.0f m/s" % [trip[0], herds, fastest])
		_check(herds >= 1 and herds <= 14, trip[0] + ": hayvonlar %d marta" % herds)
	_bank(game)
	_check(seen.size() == 2, "faqat %s ko'rindi" % [seen.keys()])
	_check(game.k.flags.has("korgan_tulki") or game.k.flags.has("korgan_jayron"), "birinchi ko'rish aytilmadi")
	Save.erase()
	print("NATIJA: hammasi joyida" if bad == 0 else "XATO: %d ta" % bad)
	game.free()
	await create_timer(0.4).timeout
	quit(mini(bad, 1))


## Chased towards the river from every side they turn along the bank.
func _bank(game: Game) -> void:
	var world := game.world
	var chased := 0
	for i in 40:
		var at := Vector2(500.0 + i * 5.0, 940.0 + (i % 8) * 6.0)
		if world.ground.height(at) < Ground.WATER + 0.7 or not world.wild.gather(["tulki", "jayron"][i % 2], at):
			continue
		world.wild.herd = world.wild.herd.filter(func(a: Dictionary) -> bool: return world.wild._dry(a.at))
		if world.wild.herd.is_empty():
			continue
		chased += 1
		world.rider.place = at + Vector2.from_angle(i * 0.7) * 18.0
		for j in 80:
			world.wild.step(0.1, true)
			for a: Dictionary in world.wild.herd:
				_check(world.ground.height(a.at) > Ground.WATER, "quvlansa suvga kirdi: %s" % a.at)
	_check(chased > 8, "daryo bo'yida sinalmadi: %d" % chased)


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		if bad < 12:
			print("XATO: ", what)
