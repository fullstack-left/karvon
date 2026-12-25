extends SceneTree
## Falling upon a passing caravan, from the button on the rope to the gate of
## the next town that has heard of it.
##   godot --headless --path game -s tests/talon.gd

const Hand := preload("res://tests/hand.gd")

var bad := 0
var game: Game


func _initialize() -> void:
	root.size = Vector2i(1280, 720)
	Save.erase()
	seed(3)
	game = load("res://scenes/main.tscn").instantiate()
	game.data.risk.max = 0.0
	game.data.risk.min = 0.0
	game.data.events.per_day = 0.0
	root.add_child(game)
	await process_frame
	for kind: String in ["karvon", "arava", "dehqon"]:
		for pick in 2:
			await _meet(kind, pick)
	for pick in 3:
		await _gate(pick)
	Save.erase()
	print("NATIJA: hammasi joyida" if bad == 0 else "XATO: %d ta" % bad)
	game.free()
	await create_timer(0.4).timeout
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		print("XATO: ", what)


func _begin() -> void:
	game.new_game(5)
	await process_frame
	game._drop_windows()
	game._forget_jobs()
	var k := game.k
	k.flags.region = 2
	k.flags.xolmat = true
	k.city = "samarqand"
	k.money = 9000
	k.guards = 7
	k.title = 1
	k.camels = 12
	game.ride_out("shoh_yoli")


func _meet(kind: String, pick: int) -> void:
	await _begin()
	var k := game.k
	var world := game.world
	world.put(Land.point(world.traffic.line, 600.0), 2.9)
	game.trip.move(world.rider.place)
	_check(not game.stops.robbery.may(), "hech kim yo'q, tugma esa bor")
	world.traffic._order = [kind]
	world.traffic._come()
	_check(world.traffic.now.get("kind") == kind, kind + " chiqmadi")
	for i in 1500:
		if game.stops.robbery.may():
			break
		world._process(0.1)
		game._process(0.0)
		if not game.windows.is_empty():
			break
	_check(game.stops.robbery.may(), kind + ": yonidan o'tyapti, tugma yo'q")
	var weight := k.load_weight()
	game.stops.robbery.ask()
	for i in 4000:
		await process_frame
		if not game.busy and game.windows.is_empty():
			break
		if game.windows.is_empty():
			continue
		var top: Screen = game.windows[-1]
		if top is BattleScreen:
			for j in 10:
				if not top.battle.ended:
					Hand.lead(top.battle, 2, 0.05)
					top.battle.tick(0.05)
		elif top is TalkScreen:
			if top.choices.is_empty() or top.at < top.lines.size() - 1:
				top._next()
			else:
				top._choose(pick)
	_check(not game.busy, kind + ": tugamadi")
	_check((k.infamy > 0.0) == (pick == 1), "%s, %d: badnomlik %.0f" % [kind, pick, k.infamy])
	_check(pick == 0 or k.load_weight() > weight, kind + ": o'lja yo'q")
	_check(k.state == Karvon.State.ROAD and not game.held, kind + ": karvon yo'lda emas")


func _gate(pick: int) -> void:
	await _begin()
	var k := game.k
	k.infamy = 80.0
	var world := game.world
	var line := world.traffic.line
	world.put(Land.point(line, Land.length(line) - 200.0), 0.0)
	game.trip.asked = true
	game.trip.resume(world.rider.place)
	game.trip.asked = true
	game.trip._far_from["buxoro"] = true
	var asked := false
	for i in 4000:
		if k.state == Karvon.State.TOWN or asked and pick == 2 and game.windows.is_empty() and not game.busy:
			break
		if game.windows.is_empty():
			world.rider.steer = (Land.point(line, Land.nearest(line, world.rider.place).along + 25.0) - world.rider.place).normalized() * 0.6
			world._process(0.1)
			game._process(0.0)
			await process_frame
			continue
		var top: Screen = game.windows[-1]
		if top is TalkScreen and top.choices.size() == 3:
			asked = true
			top._choose(pick)
		elif top is TalkScreen:
			top._next()
		await process_frame
	_check(asked, "darvozada hech kim so'ramadi")
	_check((k.state == Karvon.State.TOWN) == (pick < 2), "darvoza, %d: holat %d" % [pick, k.state])
	_check(pick == 2 or k.infamy < 80.0, "darvozadan keyin badnomlik o'zgarmadi")
	if pick == 2:
		_check(world.rider.place.distance_to(k.world.map.places.buxoro.pos) > Journey.GATE + 20.0, "darvoza ostida qoldi")
