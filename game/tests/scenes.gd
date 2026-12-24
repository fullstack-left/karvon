extends SceneTree
## What froze or crashed the game on a phone must not come back:
## a scene that stays open after the last word, smooth edges together with the
## inner buffer (memory runs out), a town that is slow to enter.
##   godot --headless --path game -s tests/scenes.gd

const Hand := preload("res://tests/hand.gd")

var bad := 0
var game: Game


func _initialize() -> void:
	_quality()
	Options.load_file()
	Options.quality = 0
	game = load("res://scenes/main.tscn").instantiate()
	root.add_child(game)
	await process_frame
	var kept := FileAccess.get_file_as_bytes(Save.FILE) if Save.exists() else PackedByteArray()
	await _talks()
	await _blades()
	await _events()
	await _towns()
	Save.erase()
	if not kept.is_empty():
		FileAccess.open(Save.FILE, FileAccess.WRITE).store_buffer(kept)
	print("NATIJA: hammasi joyida" if bad == 0 else "XATO: %d ta" % bad)
	game.free()
	await create_timer(0.4).timeout
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		print("XATO: ", what)


## godot#126228: MSAA and the inner buffer together leak in Compatibility.
func _quality() -> void:
	for level in 2:
		Quality.level = level
		var heaven := Heaven.new(Clock.new())
		var inner := heaven.env.glow_enabled or heaven.env.adjustment_enabled
		_check(not (inner and Quality.of("msaa") != Viewport.MSAA_DISABLED), "%d-daraja xotirani oqizadi: MSAA va glow/adjustment birga" % level)
		heaven.free()
	Quality.level = 0


func _on_the_road() -> void:
	game.new_game(5)
	await process_frame
	game._drop_windows()
	game.jobs.clear()
	game.busy = false
	game.k.city = "samarqand"
	game.ride_out("shoh_yoli")


## After every kind of scene on the road the camera is behind the caravan again.
func _talks() -> void:
	await _on_the_road()
	for lines: Array in [[{"who": "xolmat", "text": "a"}], [{"who": "sanjar", "text": "a"}, {"who": "zumrad", "text": "b"}], [{"who": "", "text": "a"}]]:
		game.later(func() -> void: await game.ask("", lines))
		await process_frame
		while not game.windows.is_empty():
			(game.windows[-1] as TalkScreen)._next()
			await process_frame
		await process_frame
		_check(not game.world.stage.open and not game.world.still, "gap tugadi, sahna yopilmadi: %s" % [lines[-1]])
		_check(game.world.riding, "gap tugadi, karvon yurmayapti")
		_check(game.world.stage.cast.is_empty(), "gapirganlar sahnada qolib ketdi")
	game.stops.camp()
	for i in 400:
		await process_frame
		if not game.windows.is_empty():
			(game.windows[-1] as TalkScreen).back()
	_check(not game.world.stage.open and not game.world.still, "gulxandan keyin sahna yopilmadi")


## A fight, watched and slept through: it ends, the camera comes back, and the
## words after it are there.
func _blades() -> void:
	for sleepy: bool in [false, true]:
		await _on_the_road()
		game.k.guards = 3
		game.k.trip.pos = game.world.rider.place
		game.k.trip.zone = "shoh"
		Bandits.meet(game.k, 4)
		game.later(game.settle)
		var asked := 0
		for i in 4000:
			await process_frame
			if game.windows.is_empty():
				if not game.busy:
					break
			elif game.windows[-1] is BattleScreen:
				var f: BattleScreen = game.windows[-1]
				asked += 1
				for j in 6:
					if not f.battle.ended:
						Hand.lead(f.battle, 0 if sleepy else 2, 0.05)
						f.battle.tick(0.05)
			else:
				var t: TalkScreen = game.windows[-1]
				if t.at < t.lines.size() - 1 or t.choices.is_empty():
					t._next()
				else:
					t._choose(0)
		_check(asked > 0, "jang bo'lmadi")
		_check(not game.busy and game.windows.is_empty() and game.k.state == Karvon.State.ROAD, "jang tugamadi")
		_check(not game.held and not game.world.stage.open and game.world.stage.gang.is_empty(), "jangdan keyin sahna yopilmadi")


## Every event has a scene of its own, and nothing of it is left on the road.
func _events() -> void:
	await _on_the_road()
	var stage := game.world.stage
	var hour := game.world.clock.time
	game.held = true # no words here to keep the scene open
	game.busy = true
	for id: String in game.data.event_list.keys() + ["taklif"]:
		_check(Scenery.book().has(id), "voqeaning sahnasi yo'q: " + id)
		if not Scenery.book().has(id):
			continue
		stage.dress(id)
		await process_frame
		_check(stage.open and game.world.still, "sahna ochilmadi: " + id)
		_check(stage.scenery.get_child_count() > 0 or Scenery.book()[id].get("karvon_yotadi", false), "sahna bo'sh: " + id)
		stage.clear()
		await process_frame
		_check(stage.scenery == null and game.world.hour == game.world.clock and not game.world.caravan.lead.resting and not game.world.still, "sahnadan nimadir qoldi: " + id)
		_check(game.world.caravan.riders.all(func(p: Person) -> bool: return not p.away), "karvondagi odam yo'qoldi: " + id)
	game.world.clock.time = 80.0 # the hour at which the rules are asked
	for scene: Callable in [stage.horizon.bind(9), stage.block.bind(4, "qaroqchi"), stage.dress.bind("V24")]:
		scene.call()
		await process_frame
		_check(game.world.hour.sun().y > 0.3, "sahna qorong'ida: %s" % scene.get_method())
		stage.clear()
		_check(game.world.hour == game.world.clock, "sahnadan keyin soat qaytmadi: %s" % scene.get_method())
	game.world.clock.time = hour
	game.held = false
	game.busy = false
	_check(is_equal_approx(game.world.clock.time, hour), "sahna o'yin vaqtini o'zgartirdi")


## Entering a town again and again neither slows down nor leaves anything behind.
func _towns() -> void:
	var nodes := 0.0
	for i in 8:
		game.k.city = ["samarqand", "buxoro"][i % 2]
		game.k.state = Karvon.State.TOWN
		var start := Time.get_ticks_msec()
		game._stand_in_square()
		var took := Time.get_ticks_msec() - start
		_check(i < 2 or took < 60, "shaharga kirish sekin: %d ms" % took)
		await process_frame
		await process_frame
		if i == 3:
			nodes = Performance.get_monitor(Performance.OBJECT_NODE_COUNT)
	_check(Performance.get_monitor(Performance.OBJECT_NODE_COUNT) <= nodes + 4, "har kirishda ortiqcha tugunlar qolyapti")
