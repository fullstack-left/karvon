extends SceneTree
## Somebody who reads nothing: he presses only what is lit, rides ahead along
## the road, and still brings the paper to Buxoro and sells it.
##   godot --headless --path game -s tests/first.gd

const MOST := 34 # presses in windows, words not counted

var bad := 0


func _initialize() -> void:
	Save.erase()
	for seed_value in [3, 8, 21]:
		await _first(seed_value)
	Save.erase()
	print("NATIJA: hammasi joyida" if bad == 0 else "XATO: %d ta" % bad)
	await create_timer(0.4).timeout
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		print("XATO: ", what)


func _first(seed_value: int) -> void:
	seed(seed_value)
	MarketScreen.step = 0
	var game: Game = load("res://scenes/main.tscn").instantiate()
	game.data.events.per_day = 0.0
	root.add_child(game)
	await process_frame
	game.new_game(seed_value)
	var pressed := 0
	var idle := 0
	var fast := false
	for i in 60000:
		if Story.is_done(game.k, Nudge.QUEST):
			break
		if game.windows.is_empty():
			if game.k.state != Karvon.State.ROAD or game.busy:
				await process_frame
				continue
			if not get_nodes_in_group(Nudge.GROUP).is_empty():
				fast = true
				game.set_fast(true)
				await process_frame
				await process_frame
			_ride(game)
			if i % 40 == 0:
				game.hud.refresh()
			continue
		var top: Screen = game.windows[-1]
		await process_frame
		if top is ArrivalScreen:
			top.back()
			continue
		if top is TalkScreen:
			if top.at < top.lines.size() - 1 or top.choices.is_empty():
				top._next()
			else:
				top._choose(1 if top.title.begins_with(Loc.t("qaroqchi.nom")) else 0)
			continue
		var lit := get_nodes_in_group(Nudge.GROUP).filter(func(n: Node) -> bool: return is_instance_valid(n) and top.is_ancestor_of(n) and n.is_visible_in_tree())
		if top is MapScreen and top.to == "" and top.sheet.lit != "":
			top.choose(top.sheet.lit)
			pressed += 1
		elif not lit.is_empty():
			_check(lit.size() == 1, "birdaniga %d joy yonib turibdi: %s" % [lit.size(), top.get_script().get_global_name()])
			(lit[0].get_parent() as Button).pressed.emit()
			pressed += 1
			idle = 0
		else:
			idle += 1
			if idle > 30:
				_check(false, "yonib turgan joy yo'q: %s, %s, qog'oz %d" % [top.get_script().get_global_name(), game.k.city, game.k.cargo.qogoz])
				break
	_check(Story.is_done(game.k, Nudge.QUEST), "%d: birinchi yuk sotilmadi (%s, %d-kun)" % [seed_value, game.k.city, game.k.day])
	_check(pressed <= MOST, "%d: %d marta bosildi, ko'pi bilan %d" % [seed_value, pressed, MOST])
	_check(fast, "%d: 4× yonmadi" % seed_value)
	for i in 200: # the reward is read
		await process_frame
		if not game.windows.is_empty() and game.windows[-1] is TalkScreen:
			game.windows[-1]._choose(0)
	_check(get_nodes_in_group(Nudge.GROUP).filter(func(n: Node) -> bool: return not n.is_queued_for_deletion() and game.windows[-1].is_ancestor_of(n)).is_empty(), "%d: ish tugadi, belgi yonib qoldi" % seed_value)
	print("  %d: %d bosish, %d-kun, %d tanga" % [seed_value, pressed, game.k.day, game.k.money])
	game.free()


func _ride(game: Game) -> void:
	var k := game.k
	var line := Land.path(k.world.map, game.hud.road, k.world.map.roads[game.hud.road].ends[0])
	if k.world.map.roads[game.hud.road].ends[0] == game.goal:
		line = line.duplicate()
		line.reverse()
	var near := Land.nearest(line, game.world.rider.place)
	game.world.rider.steer = (Land.point(line, near.along + 25.0) - game.world.rider.place).normalized()
	game.world.riding = true
	game.world._process(0.3)
	game._process(0.0)
