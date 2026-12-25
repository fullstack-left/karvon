extends SceneTree
## Every errand of the board, taken in town and ridden to its end in the real
## game: the den is raided, the lost are found, the treasure dug up, and what
## was promised is paid. Nothing of it stays in the land.
##   godot --headless --path game -s tests/taxta.gd

const Hand := preload("res://tests/hand.gd")

var bad := 0
var game: Game


func _initialize() -> void:
	root.size = Vector2i(1280, 720)
	Save.erase()
	seed(5)
	game = load("res://scenes/main.tscn").instantiate()
	root.add_child(game)
	await process_frame
	var found := {}
	for g in 40: # a board that has them all
		var k := _fresh(g + 1)
		Board.arrive(k)
		for job: Dictionary in Board.offers(k):
			if not found.has(job.kind):
				found[job.kind] = g + 1
	_check(found.size() == game.data.taxta.kinds.size() - 1, "hamma tur chiqmadi: %s" % [found.keys()])
	for kind: String in found:
		await _one(kind, found[kind])
	Save.erase()
	print("NATIJA: taxta joyida" if bad == 0 else "XATO: %d ta" % bad)
	game.free()
	await create_timer(0.4).timeout
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		print("XATO: ", what)


func _fresh(number: int) -> Karvon:
	game.new_game(number)
	game._drop_windows()
	game._forget_jobs()
	var k := game.k
	k.flags.region = 2
	k.title = 2
	k.guards = 12
	k.arms = {"qilich": 1, "kamon": 1, "sovut": 1}
	k.camels = 12
	k.money = 9000
	k.city = "samarqand"
	k.board = {}
	k.jobs = []
	for id: String in k.world.map.places:
		k.places[id] = true
	return k


func _one(kind: String, number: int) -> void:
	var k := _fresh(number)
	Board.arrive(k)
	game.come_to_town()
	game.town()
	game.open(BoardScreen.new(game))
	await process_frame
	_check(game.windows[-1].get_child(0) != null, "taxta oynasi bo'sh")
	var job: Dictionary = Board.offers(k).filter(func(j: Dictionary) -> bool: return j.kind == kind)[0]
	_check(Board.take(k, job), kind + ": olib bo'lmadi")
	game.windows[-1].refresh()
	await process_frame
	var money := k.money
	if kind == "buyurtma":
		k.cargo[job.good] = 300
		(game.windows[-1] as BoardScreen)._deliver(job)
		await _through(kind)
		_check(k.money >= money + int(job.pay) and k.jobs.is_empty(), "buyurtma haqi to'lanmadi")
		return
	game._drop_windows()
	game.ride_out(job.road)
	if job.has("spots"):
		var number_right: int = job.get("right", 0)
		if kind == "qidiruv": # first a wrong one
			await _reach(job.spots[(number_right + 1) % 3], kind)
			_check(k.jobs.size() == 1 and job.seen.size() == 1, "noto'g'ri joy hisobga olinmadi")
		await _reach(job.spots[number_right], kind)
		if kind == "ov" and job in k.jobs and not job.done: # thrown back: once more, with new men
			job.rest = 0
			k.guards = 14
			game.errands._asked.clear()
			await _reach(job.spots[number_right], kind)
	if kind in ["ov", "kuzatuv", "xat"]:
		if kind == "kuzatuv":
			job.ridden = 2
		_check(k.jobs.size() == 1, kind + ": erta tugadi")
		game.later(game.arrive.bind(job.to))
		await _through(kind)
	_check(k.jobs.is_empty() and k.jobs_over.is_empty(), kind + ": tugamadi")
	_check(k.money > money, kind + ": haqi to'lanmadi")
	game._drop_windows()


## Rides up to the place and answers everything that comes.
func _reach(pos: Vector2, kind: String) -> void:
	await process_frame # the last window is really gone, the land is drawn again
	await process_frame
	game.world.put(pos + Vector2(60, 0), PI)
	game.world.rider.steer = Vector2.LEFT
	for i in 400:
		if game.busy or not game.windows.is_empty():
			break
		game.world.riding = true
		game.world._process(0.1)
		game._process(0.0)
	_check(game.busy, kind + ": joyga yetdi, hech narsa bo'lmadi")
	_check(not game.world.spots.parts.is_empty(), kind + ": joyda hech narsa turmaydi")
	await _through(kind)


func _through(kind: String) -> void:
	for i in 9000:
		await process_frame
		if game.windows.is_empty():
			if not game.busy:
				return
			continue
		var top: Screen = game.windows[-1]
		if top is TownScreen or top is BoardScreen and not game.busy:
			return
		if top is TalkScreen:
			top._shown = 1e6
			if top.choices.is_empty() or top.at < top.lines.size() - 1:
				top._next()
			else:
				top._choose(range(top.choices.size()).filter(func(j: int) -> bool: return top.choices[j].get("open", true))[0])
		elif top is BattleScreen:
			for j in 10:
				if not top.battle.ended:
					Hand.lead(top.battle, 2, 0.05)
					top.battle.tick(0.05)
		elif top is Play:
			top.end(Play.GOOD)
	_check(false, kind + ": to'xtab qoldi")
