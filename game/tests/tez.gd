extends SceneTree
## The 4× button and the locked stick belong to the player: a new day, a village,
## a toll or a talk may stop the clock for a moment, but never take them away.
## And if the caravan does go slower, it is said why.
##   godot --headless --path game -s tests/tez.gd

const TICK := 0.05 # seconds of the player between two pictures

var bad := 0
var game: Game
var windows := 0 # that came up on the way


func _initialize() -> void:
	Save.erase()
	game = load("res://scenes/main.tscn").instantiate()
	game.data.risk.max = 0.0
	game.data.risk.min = 0.0
	root.add_child(game)
	await process_frame
	await _on_the_road()
	await _in_a_play()
	await _why_slow()
	Save.erase()
	print("NATIJA: hammasi joyida" if bad == 0 else "XATO: %d ta" % bad)
	game.free()
	await create_timer(0.4).timeout
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		if bad < 20:
			print("XATO: ", what)


func _begin(road: String, from: String) -> void:
	game.new_game(5)
	await process_frame
	game._drop_windows()
	game._forget_jobs()
	var k := game.k
	k.flags.region = 2
	k.flags.xolmat = true
	k.city = from
	k.money = 9000
	k.skins = 5
	k.water = k.water_room()
	game.ride_out(road)


## The thumb has locked the stick and pressed 4×.
func _let_go() -> void:
	game.touch._down(0, Vector2(200, 500))
	game.touch._move(0, Vector2(200, 300), Vector2(0, -200))
	game.touch._up(0)
	game.set_fast(true)


## The first answer to whatever is asked. False if nothing is open.
func _answer() -> bool:
	if game.windows.is_empty() and not game.busy:
		return false
	await process_frame
	if game.windows.is_empty():
		return true
	var top: Screen = game.windows[-1]
	if top is TalkScreen:
		if top.at >= top.lines.size() - 1:
			top._choose(0)
		else:
			top._next()
	else:
		top.back()
	return true


func _on_the_road() -> void:
	for trip: Array in [["shoh_yoli", "samarqand"], ["daryo_yoli", "buxoro"]]:
		await _begin(trip[0], trip[1])
		_let_go()
		_check(game.touch.locked, "dasta qotirilmadi")
		var k := game.k
		var line := Land.path(k.world.map, trip[0], trip[1])
		var days := {}
		var open := false
		var rode := 0.0
		var ticks := 0
		for i in 60000:
			if k.state == Karvon.State.TOWN:
				break
			if await _answer():
				windows += int(not open)
				open = true
				_check(Engine.time_scale == 1.0 or game.windows.is_empty(), "oyna ochiq, vaqt esa 4 barobar")
				continue
			open = false
			game._process(0.0) # as the engine does it: the parent first
			if game.busy: # something has just begun, a window or the gate
				continue
			var where := "%s, %d-kun, %d-soniya" % [trip[0], k.day, game.world.clock.time]
			_check(game.fast, where + ": 4× o'zidan o'zi o'chdi")
			_check(Engine.time_scale == 4.0, where + ": vaqt %.0f× ga tushdi" % Engine.time_scale)
			_check(game.touch.locked, where + ": qotirilgan dasta bo'shadi, karvon to'xtadi")
			if bad > 0:
				return
			var before: Vector2 = game.world.rider.place
			var near := Land.nearest(line, before)
			game.world.rider.steer = (Land.point(line, near.along + 25.0) - before).normalized() * 0.6
			game.world._process(TICK * Engine.time_scale)
			rode += before.distance_to(game.world.rider.place)
			ticks += 1
			days[k.day] = true
		_check(k.state == Karvon.State.TOWN, trip[0] + ": yetib bormadi")
		_check(days.size() >= 4, trip[0] + ": faqat %d kun yurildi" % days.size())
		_check(not game.touch.locked, trip[0] + ": shaharda ham dasta qotirilgan")
		_check(game.fast, trip[0] + ": 4× keyingi safarga qolmadi")
		print("  %s: %d kun, %d oyna, o'yinchining bir soniyasida %.1f m" % [trip[0], days.size(), windows, rode / (ticks * TICK)])
		while not (not game.windows.is_empty() and game.windows[-1] is TownScreen):
			await _answer()
	_check(windows >= 4, "yo'lda faqat %d oyna ochildi, sinov kam" % windows)


## Riding in a scene is by one's own hand and at the usual pace; then on as before.
func _in_a_play() -> void:
	await _begin("shoh_yoli", "samarqand")
	_let_go()
	Play.run(game, "iz")
	game._process(0.0)
	_check(Engine.time_scale == 1.0, "iz o'yini 4 barobar tez ketyapti")
	_check(not game.touch.locked, "iz o'yinida dasta qotirilgan holda qoldi")
	game.windows[-1].end(Play.GOOD)
	await process_frame
	await process_frame
	game._process(0.0)
	_check(game.fast and Engine.time_scale == 4.0 and game.touch.locked, "o'yindan keyin 4× yoki dasta qaytmadi")


## Hunger and thirst slow the caravan down, and the strip below says so.
func _why_slow() -> void:
	for why: Array in [["yem", "yol.och"], ["suv", "yol.chanqoq"]]:
		await _begin("qizilqum", "buxoro")
		var k := game.k
		game.data.events.per_day = 0.0
		var line := Land.path(k.world.map, "qizilqum", "buxoro")
		game.world.put(Land.point(line, Land.length(line) / 2.0), 0.0)
		game.trip.move(game.world.rider.place)
		if why[0] == "yem":
			k.money = 0
			k.guards = 0
		else:
			k.water = 0.0
		game.hud._notes.clear()
		game.trip.evening()
		_check(game.trip.pace < 1.0, why[0] + ": karvon sekinlashmadi")
		_check(game.hud._notes.any(func(n: Array) -> bool: return n[0] == Loc.letters(Loc.t(why[1]))), why[0] + ": nega sekinligi aytilmadi")
