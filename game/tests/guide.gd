extends SceneTree
## The guide leads the caravan by himself along every road, both ways: nobody
## touches the stick, the player rides second, and the gate opens in time.
##   godot --headless --path game -s tests/guide.gd

var bad := 0


func _initialize() -> void:
	Save.erase()
	var game: Game = load("res://scenes/main.tscn").instantiate()
	game.data.events.per_day = 0.0
	game.data.risk.max = 0.0
	game.data.risk.min = 0.0
	root.add_child(game)
	await process_frame
	for road: String in game.data.map.roads:
		for from: String in game.data.map.roads[road].ends:
			await _lead(game, road, from)
	Save.erase()
	print("NATIJA: hammasi joyida" if bad == 0 else "XATO: %d ta" % bad)
	game.free()
	await create_timer(0.4).timeout
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		print("XATO: ", what)


func _lead(game: Game, road: String, from: String) -> void:
	game.new_game(3)
	await process_frame
	game._drop_windows()
	game.jobs.clear()
	game.busy = false
	var k := game.k
	k.flags.region = 3
	k.flags.xolmat = true
	k.city = from
	k.skins = 5
	k.water = k.water_room()
	k.beasts.arava = 1
	_check(Beasts.hire_guide(k, road), "%s: yo'lboshchi yollanmadi" % road)
	var to := Road.other_end(k, road)
	var days: int = Road.preview(k, road).days
	game.ride_out(road)
	var second := 0
	var frames := 0
	var world := game.world
	var line: PackedVector2Array = Land.path(k.world.map, road, from)
	while k.state != Karvon.State.TOWN and frames < 60000:
		if not game.windows.is_empty(): # tolls, ferries, scenes: always the first answer
			var top: Screen = game.windows[-1]
			if top is TalkScreen and top.choices.is_empty() or top is TalkScreen and top.at < top.lines.size() - 1:
				top._next()
			elif top is TalkScreen:
				top._choose(0)
			else:
				top.back()
			await process_frame
			continue
		if game.busy:
			await process_frame
			continue
		game.touch._process(0.1)
		world.riding = true
		world._process(0.1)
		game._process(0.0)
		frames += 1
		if world.guide.active:
			var him := Vector2(world.guide.horse.position.x, -world.guide.horse.position.z)
			second += int(Land.nearest(line, him).along > Land.nearest(line, world.rider.place).along)
	_check(k.state == Karvon.State.TOWN and k.city == to, "%s, %s dan: yetib bormadi (%s)" % [road, from, world.rider.place])
	_check(second > frames * 0.95, "%s, %s dan: yo'lboshchi oldinda emas (%d / %d)" % [road, from, second, frames])
	_check(k.day - 1 <= days + 2, "%s, %s dan: %d kun yurdi, xaritada %d" % [road, from, k.day - 1, days])
	_check(not world.guide.active and not game.touch.pilot.is_valid(), "%s: yo'lboshchi shaharda ham haydayapti" % road)
	print("%-12s %-11s %d kun (xaritada %d), %d kadr" % [road, from, k.day - 1, days, frames])
	for i in 5:
		await process_frame
