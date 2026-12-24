extends SceneTree
## The guide leads the caravan by himself along every road, both ways: nobody
## touches the stick, the player rides second, and the gate opens in time.
## Whoever skips the way half-way pays the same days and the same feed.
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
	var turn := 0
	for road: String in game.data.map.roads:
		for from: String in game.data.map.roads[road].ends:
			await _lead(game, road, from)
			await _skip(game, road, from, [0.02, 0.3, 0.55, 0.8, 0.93][turn % 5])
			turn += 1
	Save.erase()
	print("NATIJA: hammasi joyida" if bad == 0 else "XATO: %d ta" % bad)
	game.free()
	await create_timer(0.4).timeout
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		print("XATO: ", what)


## Rides `part` of the road, then lets the map do the rest.
func _skip(game: Game, road: String, from: String, part: float) -> void:
	await _begin(game, road, from)
	var k := game.k
	var name := "%s, %s dan, %d%% da o'tkazildi" % [road, from, part * 100.0]
	var to := Road.other_end(k, road)
	var p := Road.preview(k, road)
	var purse := k.money
	Beasts.hire_guide(k, road)
	purse = k.money
	game.ride_out(road)
	var frames := 0
	var line := Land.path(k.world.map, road, from)
	while Land.nearest(line, game.world.rider.place).along < Land.length(line) * part and frames < 60000 and k.state == Karvon.State.ROAD:
		if await _answer(game):
			continue
		_frame(game)
		frames += 1
	while await _answer(game): # the button is not there while people talk
		pass
	Engine.time_scale = 50.0
	game.leader.skip()
	_check(game.windows.size() > 0 and game.windows[-1] is MapScreen, name + ": xarita ochilmadi")
	for i in 20000:
		if k.state == Karvon.State.TOWN and not game.busy:
			break
		if game.windows.is_empty() or not (game.windows[-1] is TalkScreen or game.windows[-1] is Play or game.windows[-1] is BattleScreen) or not await _answer(game):
			Engine.time_scale = 50.0
			await process_frame
	Engine.time_scale = 1.0
	_check(k.state == Karvon.State.TOWN and k.city == to and not Beasts.has_guide(k), name + ": yetib bormadi")
	_check(absi(k.day - 1 - p.days) <= 1, "%s: %d kun, xaritada %d" % [name, k.day - 1, p.days])
	var day: int = k.feed() + k.wages()
	if game.tale.told.is_empty(): # quests on the way bring and take money of their own
		_check(absi(purse - k.money - p.cost - p.toll) <= day + 1, "%s: %d tanga ketdi, xaritada %d" % [name, purse - k.money, p.cost + p.toll])
	_check(game.windows.any(func(w: Screen) -> bool: return w is TownScreen), name + ": shahar ochilmadi")


## Answers the window on top with its first answer. False if there is none.
func _answer(game: Game) -> bool:
	if game.windows.is_empty():
		if game.busy:
			await process_frame
		return game.busy
	var top: Screen = game.windows[-1]
	if top is TalkScreen and (top.choices.is_empty() or top.at < top.lines.size() - 1):
		top._next()
	elif top is TalkScreen:
		top._choose(0)
	else:
		top.back()
	await process_frame
	return true


func _frame(game: Game) -> void:
	game.touch._process(0.1)
	game.world.riding = true
	game.world._process(0.1)
	game._process(0.0)


func _begin(game: Game, road: String, from: String) -> void:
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


func _lead(game: Game, road: String, from: String) -> void:
	await _begin(game, road, from)
	var k := game.k
	_check(Beasts.hire_guide(k, road), "%s: yo'lboshchi yollanmadi" % road)
	var to := Road.other_end(k, road)
	var days: int = Road.preview(k, road).days
	game.ride_out(road)
	var second := 0
	var frames := 0
	var world := game.world
	var line: PackedVector2Array = Land.path(k.world.map, road, from)
	while k.state != Karvon.State.TOWN and frames < 60000:
		if await _answer(game): # tolls, ferries, scenes: always the first answer
			continue
		_frame(game)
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
