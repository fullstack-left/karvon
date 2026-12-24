extends SceneTree
## The road is alive: on every way somebody comes along, greets once, and is
## gone again; news is told at most once a day; in a town nobody is left.
##   godot --headless --path game -s tests/traffic.gd

var bad := 0
var met := {}


func _initialize() -> void:
	Save.erase()
	seed(4)
	var game: Game = load("res://scenes/main.tscn").instantiate()
	game.data.events.per_day = 0.0
	game.data.risk.max = 0.0
	game.data.risk.min = 0.0
	root.add_child(game)
	await process_frame
	game.new_game(3)
	game._drop_windows()
	game._forget_jobs()
	var k := game.k
	k.flags.region = 2
	var nodes := 0.0
	for trip: Array in [["shoh_yoli", "samarqand"], ["qizilqum", "buxoro"], ["daryo_yoli", "xiva"]]:
		k.city = trip[1]
		k.state = Karvon.State.TOWN
		k.money = 9000
		k.water = 9.0
		await _ride(game, trip[0], trip[1])
		_check(game.world.traffic.now.is_empty(), trip[0] + ": shaharda ham yo'lovchi yuribdi")
		if nodes == 0.0:
			game.world.traffic.warm()
			nodes = game.world.traffic.get_child_count()
	_check(game.world.traffic.get_child_count() == nodes, "yo'lovchilar har safar yangidan yasalyapti")
	_check(met.size() >= 4, "faqat shular uchradi: %s" % [met.keys()])
	Save.erase()
	print("  uchrashuvlar: ", met)
	print("NATIJA: hammasi joyida" if bad == 0 else "XATO: %d ta" % bad)
	game.free()
	await create_timer(0.4).timeout
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		print("XATO: ", what)


func _ride(game: Game, road: String, from: String) -> void:
	var k := game.k
	game.ride_out(road)
	var line := Land.path(k.world.map, road, from)
	var greeted: Array = []
	var told := {} # day -> pieces of news heard from those who ride by
	var hear := func(kind: String) -> void:
		greeted.append(kind)
		met[kind] = met.get(kind, 0) + 1
		_check(game.world.rider.place.distance_to(game.world.traffic.now.at) < Traffic.GREET, "uzoqdan salomlashdi")
	game.world.traffic.met.connect(hear)
	var day := k.day
	for i in 60000:
		if k.state == Karvon.State.TOWN and not game.windows.is_empty() and game.windows[-1] is TownScreen:
			break # after the first look at the town
		if game.busy or not game.windows.is_empty():
			await process_frame
			if not game.windows.is_empty() and game.windows[-1] is TalkScreen:
				var t: TalkScreen = game.windows[-1]
				t._choose(0) if t.at >= t.lines.size() - 1 else t._next()
			elif not game.windows.is_empty():
				game.windows[-1].back()
			continue
		var near := Land.nearest(line, game.world.rider.place)
		game.world.rider.steer = (Land.point(line, near.along + 25.0) - game.world.rider.place).normalized()
		game.world.riding = true
		var before := greeted.size()
		var known := k.news.filter(func(n: Dictionary) -> bool: return n.known).size()
		game.world._process(0.2)
		var now: Dictionary = game.world.traffic.now
		if not now.is_empty():
			_check(now.at.distance_to(game.world.rider.place) < Traffic.AHEAD + 70.0, "yo'lovchi juda uzoqda qoldi")
		game._process(0.0)
		if greeted.size() > before:
			told[k.day] = told.get(k.day, 0) + maxi(0, k.news.filter(func(n: Dictionary) -> bool: return n.known).size() - known)
	game.world.traffic.met.disconnect(hear)
	_check(k.state == Karvon.State.TOWN, road + ": yetib bormadi")
	_check(greeted.size() >= (k.day - day) / 2, "%s: %d kunda faqat %d kishi uchradi" % [road, k.day - day, greeted.size()])
	for d: int in told:
		_check(told[d] <= 1, "bir kunda %d ta xabar" % told[d])
