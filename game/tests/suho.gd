extends SceneTree
## The other game: bots of three tempers live a summer as Suho by the rules
## alone. The story has to end, nobody gets rich without danger, a cruel chief
## stays alone. Then the same in the 3D game, one ambush of every kind.
##   godot --headless --path game -s tests/suho.gd

const Hand := preload("res://tests/hand.gd")
const GAMES := 12
const DAYS := 140

var world := Karvon.load_world()
var bad := 0
var game: Game


func _initialize() -> void:
	for temper: String in ["adolatli", "ochko'z", "shafqatsiz"]:
		_summer(temper)
	root.size = Vector2i(1280, 720)
	Save.erase()
	Save.erase(Save.SUHO)
	seed(3)
	game = load("res://scenes/main.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await _begin()
	await _ambush()
	await _nights()
	await _forty()
	await _saved()
	Save.erase()
	Save.erase(Save.SUHO)
	print("NATIJA: hammasi joyida" if bad == 0 else "XATO: %d ta" % bad)
	game.free()
	await create_timer(0.4).timeout
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		if bad < 20:
			print("XATO: ", what)


# --- by the rules alone ---------------------------------------------------------

func _summer(temper: String) -> void:
	var ended := []
	var men := []
	var gold := []
	var storms := 0
	var held := 0
	var raids := 0
	for g in GAMES:
		var k := Outlaw.begin(world, g + 1)
		var home: Vector2 = world.map.places[Outlaw.home(k)].pos
		var over := 0
		while k.day < DAYS:
			_quests(k, "uya", temper)
			if over == 0 and Story.is_done(k, "R8"):
				over = k.day
			Outlaw.divide(k, {"adolatli": 1 if k.outlaw.loyalty > 45 else 2, "ochko'z": 0, "shafqatsiz": 1}[temper])
			while k.money > Outlaw.den_price(k) + 250 and Outlaw.dig_in(k):
				pass
			while k.money > 200 and k.guards < Outlaw.men_most(k) and Outlaw.hire(k):
				pass
			if k.money > 600:
				Outlaw.buy_pack(k)
			for kind: String in world.mulk.arms:
				var level := int(k.arms.get(kind, 0))
				if level < mini(3, k.outlaw.den) and k.money > int(world.mulk.arms[kind].price[level]) + 300:
					k.money -= int(world.mulk.arms[kind].price[level])
					k.arms[kind] = level + 1
			Outlaw.listen(k)
			var tips: Array = k.outlaw.tips.filter(func(t: Dictionary) -> bool:
				return (temper == "shafqatsiz" or not t.poor) and Outlaw.chance(k, Outlaw.awake(k, t, false)) > 0.55)
			tips.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.value + (9999 if a.poor else 0) > b.value + (9999 if b.poor else 0))
			var hiding: bool = k.outlaw.hunt > 70 and temper != "shafqatsiz"
			if tips.is_empty() or hiding:
				Outlaw.day_at(k, home, [])
			else:
				var job: Dictionary = tips[0]
				Outlaw.choose(k, job)
				var days := ceili(job.spots[0].distance_to(home) / 1150.0)
				for d in days:
					Outlaw.day_at(k, job.spots[0], [])
					_patrol(k)
				_quests(k, "yol", temper)
				var awake := Outlaw.awake(k, job, false)
				var well := k.rng.randf() < Outlaw.chance(k, awake)
				Outlaw.hurt(k, ceili(awake * 0.2) if well else ceili(k.guards * 0.3))
				if well:
					Outlaw.won(k, job)
				else:
					Outlaw.lost(k, job)
				_check(k.load_weight() <= k.capacity(), "o'lja sig'imdan oshdi")
				for d in days:
					Outlaw.day_at(k, job.spots[0], [])
					_patrol(k)
			if k.outlaw.storm:
				storms += 1
				var well := k.rng.randf() < Outlaw.chance(k, Outlaw.storm_size(k))
				held += int(well)
				Outlaw.stormed(k, well)
			_check(k.guards >= 1 and k.money >= 0 and k.outlaw.loyalty >= 0.0 and k.outlaw.hunt <= 100.0, "hisob: %s" % [k.outlaw])
		ended.append(over if over > 0 else 999)
		men.append(k.guards)
		gold.append(k.money)
		raids += k.outlaw.raids
	for list: Array in [ended, men, gold]:
		list.sort()
	print("  %-11s hikoya %3d-kunda, odam %2d, oltin %5d, karvon %.0f ta, uya bosildi %.1f marta (%d%% turdi)" % [temper, ended[GAMES / 2], men[GAMES / 2],
			gold[GAMES / 2], raids / float(GAMES), storms / float(GAMES), roundi(100.0 * held / maxi(1, storms))])
	if temper == "adolatli":
		_check(ended[GAMES / 2] >= 14 and ended[GAMES / 2] < 70 and ended[-1] < DAYS, "adolatli boshliq hikoyani tugatmadi: %s" % [ended])
		_check(men[GAMES / 2] >= 12, "adolatli boshliqning odami kam: %s" % [men])
	elif temper == "ochko'z":
		_check(men[GAMES / 2] <= 4, "ochko'z boshliqdan odam ketmadi: %s" % [men])
	else:
		_check(storms > 0, "shafqatsiz boshliqning uyasi bosilmadi")


func _patrol(k: Karvon) -> void:
	if int(k.outlaw.patrol) < 1:
		return
	var size := int(k.outlaw.patrol)
	k.outlaw.patrol = 0
	if k.rng.randf() < Outlaw.chance(k, size):
		Outlaw.gain(k, {"fear": 6, "hunt": 4, "loyalty": 4})
	else:
		Effects.lose_cargo(k, 0.6)
		Outlaw.gain(k, {"loyalty": -8, "hunt": -12})


func _quests(k: Karvon, place: String, temper: String) -> void:
	for i in 3:
		for id: String in Story.open(k, place):
			Story.start(k, id)
			var ends := Story.endings(k, id)
			var pick: String = ends[0]
			if id == "R3":
				pick = "ol" if temper == "shafqatsiz" else ("suv" if "suv" in ends and temper == "adolatli" else "otsin")
			Story.finish(k, id, pick)


# --- as it is played ------------------------------------------------------------

## Goes through whatever stands open; `pick` is the choice made everywhere.
func _through(pick := 0) -> Array:
	var seen := []
	for i in 5000:
		await process_frame
		if not game.busy and game.windows.is_empty():
			return seen
		if game.windows.is_empty():
			continue
		var top: Screen = game.windows[-1]
		if seen.is_empty() or seen[-1] != top.get_script().get_global_name():
			seen.append(top.get_script().get_global_name())
		if top is BattleScreen:
			seen.append(top.battle.mode)
			for j in 10:
				if not top.battle.ended:
					Hand.lead(top.battle, 2, 0.05)
					top.battle.tick(0.05)
		elif top is TalkScreen:
			top._shown = 1e6
			if top.choices.is_empty() or top.at < top.lines.size() - 1:
				top._next()
			else:
				top._choose(mini(pick, top.choices.size() - 1))
		else:
			top.back()
	_check(false, "to'xtab qoldi: %s" % [game.windows])
	return seen


func _begin() -> void:
	Band.start(game)
	var seen := await _through()
	var k := game.k
	_check(Outlaw.on(k) and Story.is_done(k, "R1") and "DenScreen" in seen, "boshlanishi: %s" % [seen])
	_check(game.world.caravan.lead.coat == "ot_qora" and game.world.rider.gallop, "Suho otda emas")
	_check(k.outlaw.tips.size() == 2, "ayg'oqchi hech narsa ko'rmagan")
	_check(not game.world.still and not game.held, "uyadan chiqmadi")
	game.open(DenScreen.new(game, true))
	await process_frame
	game.windows[-1].back()
	await process_frame # the cover over the land is gone
	await process_frame


func _ambush() -> void:
	var k := game.k
	for kind: String in ["tuzchi", "kambagal", "muhrli"]:
		for pick in 3 if kind == "tuzchi" else 1:
			k.guards = 8
			k.outlaw.fear = 60.0
			k.outlaw.hunt = 0.0
			k.outlaw.tips = [Outlaw._tip(k, kind)]
			Outlaw.choose(k, k.outlaw.tips[0])
			k.outlaw.fear = 30.0
			var job: Dictionary = k.jobs[-1]
			var raids: int = k.outlaw.raids
			var way := _open_side(job.spots[0])
			game.world.put(job.spots[0] + way * 70.0, way.angle() + PI)
			game.trip.resume(game.world.rider.place)
			game.world.know(k)
			game.world.rider.steer = -way
			for i in 300:
				if game.busy or not game.windows.is_empty():
					break
				game.world.riding = true
				game.world._process(0.1)
				game._process(0.0)
			_check(not game.world.spots.parts.is_empty(), kind + ": karvon qarorgohi yo'q")
			var seen := await _through(pick)
			_check(("karvon" in seen) == (kind != "kambagal" and pick == 0) or pick == 1, "%s, %d: %s" % [kind, pick, seen])
			_check((k.outlaw.raids > raids or pick == 2 or int(k.outlaw.loyalty) < 100) and k.state == Karvon.State.ROAD, kind + ": tugamadi")
			_check(not game.world.timeless and not game.held and game.world.caravan.visible, kind + ": sahnadan nimadir qoldi")
			k.jobs.clear()


## From where one can ride straight up to it.
func _open_side(at: Vector2) -> Vector2:
	for i in 12:
		var way := Vector2.from_angle(i * TAU / 12.0)
		var free := true
		for far in range(4, 74, 4):
			var p := at + way * far
			free = free and game.world.ground.height(p) > Ground.WATER + 0.5 and not game.world.places.solid(p)
		if free:
			return way
	return Vector2.RIGHT


## A patrol on the road, horsemen in the den, a gate, a passing caravan.
func _nights() -> void:
	var k := game.k
	for pick in 3:
		k.guards = 9
		k.money = 3000
		k.outlaw.patrol = 5
		game.later(game.stops.band.evening)
		var seen := await _through(pick)
		_check(("navkar" in seen) == (pick == 0) and k.outlaw.patrol == 0, "navkarlar, %d: %s" % [pick, seen])
	k.outlaw.storm = true
	game.world.put(k.world.map.places[Outlaw.home(k)].pos + Vector2(40, 0), PI)
	game.later(game.stops.at_place.bind(Outlaw.home(k)))
	var seen := await _through()
	_check("navkar" in seen and not k.outlaw.storm, "uyani bosish: %s" % [seen])
	game.world.put(Vector2(150, 20), PI)
	game.trip.resume(game.world.rider.place)
	game.trip._far_from["buxoro"] = true
	game.trip.asked = true
	game.trip.move(Vector2(50, 10))
	await _through()
	_check(k.state == Karvon.State.ROAD and game.world.rider.place.length() > 100.0, "qaroqchi shaharga kirdi")
	game.later(game.stops.band.passing.bind("karvon", game.world.rider.place + Vector2(20, 0)))
	seen = await _through()
	_check("karvon" in seen, "o'tayotgan karvon: %s" % [seen])


## The night of the storm and the end of the story, both ways.
func _forty() -> void:
	var k := game.k
	for id: String in ["R2", "R3", "R4", "R5"]:
		if not k.quests.has(id):
			Story.start(k, id)
			Story.finish(k, id, Story.endings(k, id)[0])
	k.outlaw.raids = 9
	k.outlaw.storm = false
	k.guards = 12
	game.later(game.stops.band.come)
	var seen := await _through()
	_check(Story.is_done(k, "R6") and Story.is_done(k, "R7") and "karvon" in seen, "qirq tuya: %s" % [seen])
	_check(game.world.edge_storm == 0.0 and not game.world.timeless, "bo'ron qolib ketdi")
	game.later(game.stops.band.come)
	await _through(1)
	_check(Story.is_done(k, "R8"), "hikoya tugamadi")


## Each game has its own file; the merchant rides Oqbosh again.
func _saved() -> void:
	game.save()
	_check(Save.exists(Save.SUHO) and not Save.exists(), "Suho karvonning faylini bosib ketdi")
	var raids: int = game.k.outlaw.raids
	game.leave_game()
	await process_frame
	_check(game.load_game(Save.SUHO) and game.k.outlaw.raids == raids, "Suho saqlanmadi")
	await _through()
	game.new_game(5)
	await process_frame
	game._drop_windows()
	game._forget_jobs()
	game.k.city = "samarqand"
	game.ride_out("shoh_yoli")
	_check(game.world.caravan.lead.coat == "oqbosh" and not game.world.rider.gallop and not Outlaw.on(game.k), "karvonboshi otda qoldi")
