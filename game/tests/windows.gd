extends SceneTree
## Plays through the real windows: a hand that presses any button it sees.
## Nothing may break, nobody may get stuck, no text may leave the screen.
##   godot --headless --path game -s tests/windows.gd

const SIZE := Vector2i(1280, 720)
const TOWNS := {"samarqand": 1, "buxoro": 1, "xiva": 1}

const Hand := preload("res://tests/hand.gd")
var bad := 0
var game: Game
var rng := RandomNumberGenerator.new()
var seen := {}
var pressed := 0
var trips := 0
var kept: PackedByteArray


func _initialize() -> void:
	root.size = SIZE
	root.content_scale_size = SIZE
	root.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_IGNORE # the headless window is square
	kept = FileAccess.get_file_as_bytes(Save.FILE) if Save.exists() else PackedByteArray()
	Save.erase()
	for seed_value in [1, 2, 3]: # each journey in another language
		Options.load_file()
		Options.language = Loc.NAMES.keys()[seed_value - 1]
		Options.save_file()
		await _play(seed_value, 700)
	await _robbed()
	for screen: Screen in [PauseScreen.new(game), OptionsScreen.new(game), JournalScreen.new(game)]:
		game.open(screen)
		await process_frame
		_see()
		screen.back()
	await _saved()
	for name: String in ["TownScreen", "MarketScreen", "DealScreen", "HaggleScreen", "InnScreen", "MulkScreen", "QalaScreen", "QalaStore", "BoardScreen", "CaravanScreen", "GoodScreen", "JournalScreen", "MapScreen", "TalkScreen", "BattleScreen", "OptionsScreen", "PauseScreen", "MenuScreen"]:
		_check(seen.has(name), "bu oyna biror marta ochilmadi: " + name)
	_check(trips >= 6, "qo'l faqat %d marta shaharga yetdi" % trips)
	Options.language = "uz"
	Options.save_file()
	Save.erase()
	if not kept.is_empty():
		FileAccess.open(Save.FILE, FileAccess.WRITE).store_buffer(kept)
	print("%d tugma bosildi, %d safar, oynalar: %d xil" % [pressed, trips, seen.size()])
	print("NATIJA: hammasi joyida" if bad == 0 else "XATO: %d ta" % bad)
	game.free()
	await create_timer(1.0).timeout # the sound server lets go of the last sounds
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		if bad < 15:
			print("XATO: ", what)


func _start() -> void:
	if game:
		game.free()
	game = load("res://scenes/main.tscn").instantiate()
	root.add_child(game)
	await process_frame


func _play(seed_value: int, steps: int) -> void:
	rng.seed = seed_value
	seed(seed_value)
	await _start()
	_see()
	game.new_game(seed_value)
	var quiet := 0
	var last_city := game.k.city
	for i in steps:
		await process_frame
		if not is_instance_valid(game): # another quality was chosen: the world was made anew
			await process_frame
			game = root.get_children().filter(func(n: Node) -> bool: return n is Game)[-1]
		while not game.windows.is_empty() and game.windows[-1] is MapScreen and game.windows[-1]._moving:
			Engine.time_scale = 60.0
			await process_frame
		Engine.time_scale = 1.0
		if game.k == null:
			game.new_game(seed_value + i)
		if game.windows.is_empty():
			_ride()
			quiet += 1
			_check(quiet < 4000, "oyna ochilmay qoldi: %s, %s" % [game.world.rider.place, game.k.state])
			if quiet >= 4000:
				return
			continue
		quiet = 0
		_see()
		if game.k.state == Karvon.State.TOWN and game.k.city != last_city:
			last_city = game.k.city
			trips += 1
		_press()
	await _finish()


## A scene that is cut off in the middle keeps its waiting words in memory, and
## Godot calls that an error at the exit. So it is played to its end.
func _finish() -> void:
	for i in 4000:
		if not game.busy or (game.windows.size() == 1 and game.windows[0] is TownScreen):
			return
		if not game.windows.is_empty() and game.windows[-1] is BattleScreen:
			var battle: Battle = game.windows[-1].battle # the next window may open at any of these
			battle.decide(false)
			battle.tick(3.0)
			battle.tick(0.1)
		elif not game.windows.is_empty():
			_press()
		await process_frame
		if not is_instance_valid(game):
			await process_frame
			game = root.get_children().filter(func(n: Node) -> bool: return n is Game)[-1]


## Whether robbers come and blades are drawn is left to chance above. Here they
## come until it has happened once.
func _robbed() -> void:
	for i in 20:
		if seen.has("BattleScreen"):
			return
		await _start()
		game.new_game(50 + i)
		game._drop_windows()
		game._forget_jobs()
		game.k.guards = 3
		game.ride_out("shoh_yoli")
		game.k.trip.pos = game.world.rider.place
		game.k.trip.zone = "shoh"
		Bandits.meet(game.k, 4)
		game.later(game.settle)
		for j in 4000: # to the end, a fight cut short leaves its waiting words behind
			await process_frame
			if game.windows.is_empty():
				if not game.busy:
					break
				continue
			_see()
			_press()


## Half a minute on the road in one go, straight towards the goal.
func _ride() -> void:
	var k := game.k
	if k.state != Karvon.State.ROAD or game.busy:
		return
	if rng.randf() < 0.004:
		game.stops.camp()
		return
	if rng.randf() < 0.02:
		game.open([CaravanScreen, MapScreen][rng.randi() % 2].new(game))
		return
	if Beasts.has_guide(k) and rng.randf() < 0.05:
		game.leader.skip()
		return
	var goal: Vector2 = k.world.map.places[game.goal].pos
	var line: PackedVector2Array = k.world.map.roads[game.hud.road].line
	if k.world.map.roads[game.hud.road].ends[0] == game.goal:
		line = line.duplicate()
		line.reverse()
	for i in 25:
		if game.busy or not game.windows.is_empty() or k.state != Karvon.State.ROAD:
			return
		var near := Land.nearest(line, game.world.rider.place)
		var ahead := Land.point(line, near.along + 25.0) if near.far < 300.0 else goal
		game.world.rider.steer = (ahead - game.world.rider.place).normalized()
		game.world.riding = true
		game.world._process(0.3)
		game._process(0.0)


func _press() -> void:
	var top: Screen = game.windows[-1]
	if top is BattleScreen:
		if rng.randf() < 0.01:
			top.back()
		elif not top.battle.ended:
			Hand.lead(top.battle, rng.randi() % 3, 0.05)
			top.battle.tick(0.05)
		return
	if top is ArrivalScreen: # a touch anywhere ends it
		top.back()
		return
	if top is TalkScreen and top.at < top.lines.size() - 1:
		top._next()
		return
	if top is MapScreen and not top._moving and top.to == "" and game.k.state == Karvon.State.TOWN and rng.randf() < 0.9:
		var known: Array = game.k.world.map.places.keys().filter(top.sheet.shown)
		if rng.randf() < 0.6: # mostly to a town one can go to
			known = Road.options(game.k).map(func(r: String) -> String: return Road.other_end(game.k, r))
		top.choose(known[rng.randi() % known.size()])
		return
	var buttons := top.find_children("*", "Button", true, false).filter(func(b: Button) -> bool:
		return b.is_visible_in_tree() and not b.disabled)
	if buttons.size() > 1 and top is TownScreen and rng.randf() < 0.3: # do not stay in town for ever
		buttons = [buttons[-1]]
	if buttons.size() > 2 and top is MapScreen and top.road != "" and rng.randf() < 0.7:
		buttons = buttons.slice(-2) # the ways to go
	if buttons.is_empty():
		if top is TalkScreen:
			top._next()
		elif not (top is MapScreen and top._moving):
			_check(false, "bosadigan tugma yo'q: " + _name(top))
			top.back()
		return
	pressed += 1
	buttons[rng.randi() % buttons.size()].pressed.emit()


func _name(screen: Screen) -> String:
	return screen.get_script().get_global_name()


## Looks at the window the way a tester does: sizes and edges.
func _see() -> void:
	var top: Screen = game.windows[-1]
	seen[_name(top)] = true
	if top is MenuScreen: # its tags fall onto the rope first
		top._time = 9.0
		top._process(0.0)
	for node: Node in top.find_children("*", "Control", true, false):
		var c := node as Control
		if not c.is_visible_in_tree():
			continue
		var r := c.get_global_rect()
		if c is Button:
			_check(minf(r.size.x, r.size.y) >= 48.0, "%s: kichik tugma \"%s\" %s" % [_name(top), c.text, r.size])
		var inside := false
		var up := c.get_parent()
		while up is Control:
			inside = inside or up is ScrollContainer
			up = up.get_parent()
		if (c is Label or c is Button) and not inside and r.size.x > 1.0:
			_check(r.position.x >= -1.0 and r.end.x <= SIZE.x + 1.0 and r.position.y >= -1.0 and r.end.y <= SIZE.y + 1.0,
					"%s: ekrandan chiqib ketdi \"%s\" %s" % [_name(top), c.text, r])


## The arrows of the bazaar: up and down again costs nothing on the same day.
func _arrows() -> void:
	var k := game.k
	var market := MarketScreen.new(game)
	game.open(market)
	var money := k.money
	var had: int = k.cargo.tuz
	MarketScreen.step = 1
	market._move("tuz", true)
	_check(k.cargo.tuz == had + 5 and k.money < money, "yashil strelka 5 ta olmadi")
	MarketScreen.step = 3
	market._move("tuz", false)
	_check(k.cargo.tuz == had and k.money == money, "qizil strelka bugun olinganini qaytarmadi")
	market._move("tuz", false)
	_check(k.money == money and market._said != "" and not market._fine, "yo'q molni sotib bo'lmasligi aytilmadi")
	MarketScreen.step = 0
	market.back()


## Closed in the middle of the desert and opened again.
func _saved() -> void:
	await _start()
	game.new_game(5)
	for i in 400:
		await process_frame
		if not game.windows.is_empty():
			if game.windows[-1] is TownScreen:
				break
			_press()
	Market.buy(game.k, "qogoz", 10)
	game.k.title = 3
	game.k.money += 60000
	Estate.build_shop(game.k)
	for i in MulkScreen.TABS.size():
		MulkScreen.tab = i
		var own := MulkScreen.new(game)
		game.open(own)
		await process_frame
		_see()
		own.back()
	game.k.flags.qala_hujjat = true
	Fort.found(game.k, "qala_bog")
	Fort.grow(game.k)
	for i in 3:
		QalaScreen.page = i % 2
		var fort: Screen = QalaScreen.new(game) if i < 2 else QalaStore.new(game)
		game.open(fort)
		await process_frame
		_see()
		fort.back()
	game.k.fort = {}
	game.world.unlook()
	Board.arrive(game.k)
	game.k.money += 5000
	Board.take(game.k, Board.offers(game.k)[0])
	var board := BoardScreen.new(game)
	game.open(board)
	await process_frame
	_see()
	board.back()
	game.k.jobs = []
	game.k.title = 0
	for screen: Screen in [StoreScreen.new(game), MarketScreen.new(game), InnScreen.new(game), DealScreen.new(game, "qogoz", "ol"), DealScreen.new(game, "tuz", "ol")]:
		game.open(screen)
		await process_frame
		_see()
		screen.back()
	_arrows()
	await _hour()
	game.k.guards = 1 # the longest card: two roads, a toll, an order, danger, a road one knows
	game.k.flags.yurgan_shoh_yoli = true
	game.k.flags.yurgan_qum_yoli = true
	var map := MapScreen.new(game)
	game.open(map)
	for town: String in ["buxoro", "shahrisabz", "xiva", "samarqand", "rustam_saroyi", "qarnob_qudugi"]:
		map.choose(town)
		for r in map._ways(town) if town != "samarqand" else ["shoh_yoli"]:
			map.road = r
			map.refresh()
			await process_frame
			await process_frame
			_see()
	map.close()
	game.k.guards = 0
	game.ride_out("shoh_yoli")
	for i in 60:
		await process_frame
		_ride()
	var place := game.world.rider.place
	var time := game.world.clock.time
	var before := var_to_str(game.k.to_save())
	game.save()
	await _start()
	game.new_game(8)
	game.leave_game()
	_check(game.load_game(), "saqlangan safar ochilmadi")
	_check(game.world.clock.dusk.get_connections().size() == 1, "eski safar hali ham kun sanayapti")
	_check(game.world.rider.place.distance_to(place) < 0.1 and absf(game.world.clock.time - time) < 0.1, "boshqa joyda ochildi")
	_check(var_to_str(game.k.to_save()) == before, "saqlangan safar boshqacha")
	_check(game.hud.road == "shoh_yoli" and not game.world.traffic.line.is_empty(), "saqlangan safarda yo'l chizig'i ko'rinmaydi")


## The menu lives by night. A journey taken up again keeps its own hour.
func _hour() -> void:
	game.save()
	var money := game.k.money
	game.leave_game()
	for i in 5:
		await process_frame
	game.load_game()
	for i in 4:
		await process_frame
	var hour: float = Plan.all().places[game.k.city].hour
	_check(absf(game.world.clock.time - hour) < 0.5, "saqlangan safar tunda ochildi: %.1f, kerak %.1f" % [game.world.clock.time, hour])
	_check(game.k.money == money, "saqlangan pul boshqa")
