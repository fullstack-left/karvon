extends SceneTree
## The first version from the menu to the last word, in the real game: windows,
## scenes, rides over the land, fights, played scenes. Money is given, the way
## is not. Whoever follows the journal must reach the end of 2.9.
##   godot --headless --path game -s tests/whole.gd

const MOST := 400000 # steps

const Hand := preload("res://tests/hand.gd")
var bad := 0
var game: Game
var first := true # which hand plays: the one that takes the first answer and wins, or the other
var stuck := 0
var line := PackedVector2Array()
var trips := 0
var played := {}


func _initialize() -> void:
	root.size = Vector2i(1280, 720)
	root.content_scale_size = Vector2i(1280, 720)
	root.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_IGNORE
	for hand: bool in [true, false]:
		first = hand
		await _journey(11 if hand else 12)
	Save.erase()
	print("NATIJA: hammasi joyida" if bad == 0 else "XATO: %d ta" % bad)
	await create_timer(0.4).timeout
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		print("XATO: ", what)


func _journey(seed_value: int) -> void:
	Save.erase()
	seed(seed_value)
	trips = 0
	stuck = 0
	played = {}
	game = load("res://scenes/main.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.new_game(seed_value)
	var k := game.k
	var before := ""
	var same := 0
	for i in MOST:
		if Story.is_done(k, "2.9") and not game.busy:
			break
		var now := "%s %s %d %d %s" % [k.state, k.city, k.day, k.quests.size(), game.world.rider.place.round()]
		same = same + 1 if now == before else 0
		before = now
		if same > 4000:
			_check(false, "qotib qoldi: %s, %s, oynalar %s, band %s" % [now, Story.journal(k), game.windows.map(func(w: Screen) -> String: return w.get_script().get_global_name()), game.busy])
			break
		if not game.windows.is_empty():
			await process_frame
			if not game.windows.is_empty():
				_answer(game.windows[-1])
		elif game.busy or game.held:
			await process_frame
		elif k.state == Karvon.State.ROAD:
			_ride()
			if i % 200 == 0:
				await process_frame
		else:
			await process_frame
	_check(Story.is_done(k, "2.9"), "hikoya tugamadi: %s (%d-kun, %s)" % [Story.journal(k), k.day, k.city])
	_check(Story.home(k) == 3, "saroy qaytmadi")
	_check(k.ledger.size() >= mini(trips, Ledger.KEEP), "daftarda %d yozuv, %d safar" % [k.ledger.size(), trips])
	_check(k.flags.get("yulduz", false), "yulduzli kecha bo'lmadi")
	for what: String in ["WallPlay", "StarPlay", "BellPlay"] + (["TrackPlay"] if first else []): # the other lets Oyto'ldi lead
		_check(played.has(what), "o'ynalmadi: " + what)
	print("  %s qo'l: %d-kun, %d safar, %d topshiriq, o'yinlar %s" % ["birinchi" if first else "ikkinchi", k.day, trips, k.quests.size(), played.keys()])
	game.free()
	await process_frame


# --- what to do next ----------------------------------------------------------

## [town or place to reach, good to carry, units] for the next step of the story.
func _want() -> Array:
	var k := game.k
	for id: String in k.world.story.quests:
		var q: Dictionary = k.world.story.quests[id]
		if not q.get("main") or Story.is_done(k, id):
			continue
		if k.quests.has(id):
			var w: Dictionary = q.get("wait", {})
			if w.has("sold"):
				return [w.sold.city, w.sold.good, int(w.sold.units)]
			if w.has("order"):
				return [w.order, q.order.good, int(q.order.units)]
			if w.has("reach"):
				if Story.is_done(k, "2.6") or k.city != w.reach:
					return [w.reach, "", 0]
			continue
		if not q.get("need", {}).get("done", []).all(func(d: String) -> bool: return Story.is_done(k, d)):
			continue
		return [q.place, "", 0]
	return ["", "", 0]


func _in_town(top: TownScreen) -> void:
	var k := game.k
	k.money = maxi(k.money, 9000)
	k.guards = maxi(k.guards, 7)
	while k.skins < int(k.world.water.skins_max) and k.buy_skin():
		pass
	k.water = k.water_room()
	if not game.tale.people().is_empty():
		var before: int = k.quests.values().filter(func(q: Dictionary) -> bool: return q.done).size() + k.quests.size()
		if stuck < 6:
			stuck += 1
			top._meet()
			return
		_check(false, "odam bilan gaplashib bo'lmadi: %s, %d" % [game.tale.people(), before])
	stuck = 0
	var want := _want()
	for good: String in k.world.goods: # sells what this town wants of it
		if Market.sellable(k, good) > 0 and (good != want[1] or want[0] == k.city):
			var purse := Tally.take(k)
			Market.sell(k, good, 999)
			game.tale.after(purse)
			if game.busy:
				return
	if want[1] != "" and want[0] != k.city:
		if k.cargo[want[1]] < want[2] and Market.in_stock(k, want[1]):
			Market.buy(k, want[1], want[2] - k.cargo[want[1]])
	_check(want[0] != "", "kundalikda keyingi qadam yo'q: " + Story.journal(k))
	_set_off(want[0])


## Rides to a town by the towns between, to a place by the road next to it.
func _set_off(to: String) -> void:
	var k := game.k
	var map: Dictionary = k.world.map
	var road := ""
	line = PackedVector2Array()
	if to == k.city or to == "": # something else is waited for: a short trip and back
		road = Road.options(k)[trips % Road.options(k).size()]
	elif "sh" in map.places[to].type:
		var next: String = Land.route(map, k.city, to, k.open_cities())[0]
		for r in Road.options(k):
			if Road.other_end(k, r) == next and (road == "" or map.roads[r].length < map.roads[road].length):
				road = r
	else:
		var least := INF
		for r in Road.options(k):
			var far: float = Land.nearest(map.roads[r].line, map.places[to].pos).far
			if far < least:
				least = far
				road = r
		line = Land.path(map, road, k.city, [to])
	if line.is_empty():
		line = Land.path(map, road, k.city)
	trips += 1
	game.ride_out(road)


# --- hands --------------------------------------------------------------------

func _answer(top: Screen) -> void:
	if top is TalkScreen:
		top._shown = 1e6
		if top.at < top.lines.size() - 1 or top.choices.is_empty():
			top._next()
			return
		var open: Array = range(top.choices.size()).filter(func(i: int) -> bool: return top.choices[i].get("open", true) and top.choices[i].text != Loc.t("keyinroq"))
		var ferry: bool = top.choices[0].text == Loc.t("kema.otaman")
		top._choose(open[0] if first or ferry else open[mini(1, open.size() - 1)])
	elif top is Play:
		played[top.get_script().get_global_name()] = true
		if first:
			top.end(Play.GOOD)
		else:
			top.back()
	elif top is BattleScreen:
		if trips % 3 == 2 and top._time < BattleScreen.CHANCE:
			top.back()
		elif not top.battle.ended:
			Hand.lead(top.battle, 2, 0.05)
			top.battle.tick(0.05)
	elif top is TownScreen:
		_in_town(top)
	else:
		top.back()


func _ride() -> void:
	var here := game.world.rider.place
	for i in 20:
		if game.busy or not game.windows.is_empty() or game.k.state != Karvon.State.ROAD:
			return
		here = game.world.rider.place
		var near := Land.nearest(line, here)
		game.world.rider.steer = (Land.point(line, near.along + 22.0) - here).normalized()
		game.world.riding = true
		game.world._process(0.25)
		game._process(0.0)
