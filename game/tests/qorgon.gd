extends SceneTree
## The fort as the player lives it: he comes by, founds it, looks after it,
## a rider finds him on the road and in a town, and he stands before the gate.
##   godot --headless --path game -s tests/qorgon.gd

const Hand := preload("res://tests/hand.gd")

var bad := 0
var game: Game
var seen := {} # windows that came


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
	await _found()
	await _quests()
	await _raid(false, 0)
	await _raid(false, 1)
	await _raid(true, 0)
	await _by_map()
	await _old_game()
	Save.erase()
	print("NATIJA: hammasi joyida" if bad == 0 else "XATO: %d ta" % bad)
	game.free()
	await create_timer(0.4).timeout
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		print("XATO: ", what)


func _begin(fort := 0) -> void:
	game.new_game(5)
	await process_frame
	game._drop_windows()
	game._forget_jobs()
	var k := game.k
	k.flags.region = 2
	k.flags.qala_hujjat = true
	k.city = "samarqand"
	k.money = 200000
	k.guards = 7
	k.title = 2
	k.camels = 12
	if fort > 0:
		Fort.found(k, "qala_bog")
		while k.fort.step < fort:
			Fort.grow(k)
		k.fort.people = 18
		k.fort.built.soqchi = 2
		k.fort.hands = {"dehqon": 4, "soqchi": 6}
		k.flags.qala_himoya = 0
	game.ride_out("shoh_yoli")


## Goes through whatever stands open; `picks` are the choices, the last one stays.
func _through(picks: Array = [0]) -> void:
	seen = {}
	var n := 0
	for i in 6000:
		await process_frame
		if not game.busy and (game.windows.is_empty() or game.windows[-1] is TownScreen):
			return
		if game.windows.is_empty():
			continue
		var top: Screen = game.windows[-1]
		seen[top.get_script().get_global_name()] = true
		if top is BattleScreen:
			for j in 10:
				if not top.battle.ended:
					_check(top.battle.mode == "qala", "jang turi: " + top.battle.mode)
					Hand.lead(top.battle, 2, 0.05)
					top.battle.tick(0.05)
		elif top is TalkScreen:
			top._shown = 1e6
			if top.choices.is_empty() or top.at < top.lines.size() - 1:
				top._next()
			else:
				top._choose(mini(picks[mini(n, picks.size() - 1)], top.choices.size() - 1))
				n += 1
		elif top is MapScreen:
			if not top._moving:
				return
		else:
			top.back()
	_check(false, "to'xtab qoldi: %s" % [game.windows])


func _ride_to(id: String) -> void:
	var world := game.world
	var line := world.traffic.line
	var along: float = Land.nearest(line, world.places.map.places[id].pos).along
	world.put(Land.point(line, along - 190.0), 0.0)
	game.trip.resume(world.rider.place)
	for i in 900:
		if game.busy or not game.windows.is_empty():
			return
		world.rider.steer = (Land.point(line, Land.nearest(line, world.rider.place).along + 25.0) - world.rider.place).normalized() * 0.6
		world._process(0.1)
		game._process(0.0)
	_check(false, id + ": yonidan o'tdi, hech narsa bo'lmadi")


func _found() -> void:
	await _begin()
	var k := game.k
	await _ride_to("qala_bog")
	await _through([0])
	_check(Fort.at(k, "qala_bog"), "qal'aga asos solinmadi")
	_check(seen.has("QalaScreen"), "qal'a oynasi ochilmadi")
	_check(k.quests.has("Q2") and k.fort.people == int(game.data.qala.first) + 2, "Q2 boshlanmadi, odam %d" % k.fort.get("people", 0))
	_check(not game.held and not game.world.still and k.state == Karvon.State.ROAD, "qal'adan keyin yo'lga qaytmadi")
	_check(game.world.places.grown.get("qala_bog") == 1, "3D qal'a o'smadi")
	Fort.grow(k)
	game.world.know(k)
	_check(game.world.places.built.has("qala_bog") and game.world.places.solids.qala_bog.size() > 12, "devor qurilmadi")


## All quests of the fort, one after another, with every kind of answer.
func _quests() -> void:
	for pick in 3:
		await _begin(5)
		var k := game.k
		k.flags.qala_himoya = 1
		for id: String in ["Q2", "Q3", "Q4", "Q5", "Q6", "Q7"]:
			_check(id in Story.open(k, "qala_bog"), "%s ochilmadi, javob %d" % [id, pick])
			game.later(game.tale.quest.bind(id))
			await _through([pick])
			_check(Story.is_done(k, id), "%s tugamadi, javob %d" % [id, pick])
		_check(game.place_name("qala_bog") in ["Yulduz qo'rg'on", "Rustamobod", "Oqbosh qal'a"].map(Loc.letters), "nomi: " + game.place_name("qala_bog"))
		_check(Fort.idle(k) >= 0, "odam hisobi")


## `town`: he hears of it in Samarqand. Choice 0 is to ride there.
func _raid(town: bool, pick: int) -> void:
	await _begin(3)
	var k := game.k
	if town:
		k.state = Karvon.State.TOWN
		game.come_to_town()
		game.town()
	else:
		var line := game.world.traffic.line
		game.world.put(Land.point(line, 500.0), 2.0)
		game.trip.resume(game.world.rider.place)
	var place := game.world.rider.place
	k.fort.raid = k.day + int(game.data.qala.warn) + 1
	k.pass_day()
	_check(Fort.threat(k) == 2, "chopar kelmadi")
	var guards := k.guards
	game.later(game.stops.lord.news)
	await _through([pick])
	_check(seen.has("BattleScreen") == (pick == 0), "jang: %s" % [seen.keys()])
	_check(k.guards <= guards and k.guards >= guards - 3, "qo'riqchi hisobi: %d edi, %d qoldi" % [guards, k.guards])
	_check(Fort.threat(k) == (-1 if pick == 0 else 2), "hujum yana kutilyapti: %d" % Fort.threat(k))
	_check(game.world.rider.place.distance_to(place) < 3.0, "joyiga qaytmadi: %.0f m" % game.world.rider.place.distance_to(place))
	_check((k.state == Karvon.State.TOWN) == town and not game.held and not game.world.timeless, "holat")


## Over the map the caravan calls there as well.
func _by_map() -> void:
	await _begin(2)
	var k := game.k
	k.state = Karvon.State.TOWN
	k.trip = {}
	game.come_to_town()
	game.town()
	k.flags.yurgan_shoh_yoli = true
	k.quests.Q2 = {"done": true, "have": 0, "until": 0, "end": "yashir"}
	game.tale.told.append("Q2")
	var fetched := k.cargo.sopol as int
	k.fort.store.sopol = 5.0
	Road.depart(k, "shoh_yoli")
	var out := {"places": []}
	for i in 6:
		if k.state == Karvon.State.ROAD:
			out = Road.next_day(k)
			if "qala_bog" in out.places:
				break
	_check("qala_bog" in out.places and game.stops.waits("qala_bog"), "xaritada qal'a yonidan o'tmadi")
	game.later(game.stops.call_at.bind("qala_bog"))
	await _through()
	_check(seen.has("QalaScreen"), "xaritadan yurganda qal'a oynasi ochilmadi")
	_check(k.cargo.sopol == fetched, "mol o'z-o'zidan ko'chdi")


## Another game begins: the walls of the last one are gone.
func _old_game() -> void:
	game.new_game(6)
	await process_frame
	game._drop_windows()
	game._forget_jobs()
	game.k.city = "samarqand"
	game.ride_out("shoh_yoli")
	_check(game.world.places.grown.get("qala_bog", 0) == 0, "eski o'yinning qal'asi qoldi")
	_check(Fort.news(game.k).is_empty() and game.place_name("qala_bog") == Loc.letters("Bog' qo'rg'oni"), "yangi o'yinda qal'a bor")
