class_name Errands
extends RefCounted
## The errands of the board as the player goes through them: what happens at a
## den, at the last camp of a lost caravan, at three stones, and what he hears
## when one is over. The rules are in Board.

const AGAIN := 90.0 # metres: who has ridden so far away is asked anew

var game: Game
var k: Karvon
var _asked := {} # job and number of the place -> where it is


func _init(owner_game: Game) -> void:
	game = owner_game
	k = game.k


## Call while riding.
func look(pos: Vector2) -> void:
	if k.jobs.is_empty():
		return
	for id: String in _asked.keys():
		if _asked[id].distance_to(pos) > AGAIN:
			_asked.erase(id)
	var s := Board.here(k, pos)
	if s.is_empty():
		return
	var id := "%d_%d" % [s[0].id, s[1]]
	if not _asked.has(id):
		_asked[id] = s[2]
		game.later(func() -> void: await _reach(s[0], s[1], s[2]))


func _reach(job: Dictionary, number: int, pos: Vector2) -> void:
	match job.kind:
		"ov", "qaytar": await _den(job, pos)
		"qidiruv": await _lost(job, number)
		"xazina": await _treasure(job)
		"talon": await game.stops.band.ambush(job, pos)
	game.world.spots.know(k)
	game.save()


func _den(job: Dictionary, pos: Vector2) -> void:
	var spec := Board.spec(k, job)
	var i := await game.ask(spec.name, [{"who": "", "text": Loc.t("taxta.uya", {"n": int(job.size)})}], [
		{"text": Loc.t("taxta.bosaman"), "kind": "", "hint": Loc.t("qaroqchi.jang_izoh", {"n": k.guards})},
		{"text": Loc.t("keyinroq"), "kind": "TugmaKul"}])
	if i != 0:
		return
	var before := Tally.take(k)
	var out := await Fight.battle(game, int(job.size), "", pos)
	if not out.fought:
		out.won = k.rng.randf() < Bandits.duel_chance(k, int(job.size))
		out.fallen = 1 if out.won else ceili(k.guards * 0.3)
		out.beaten = int(job.size) / 2
	Bandits.hurt_men(k, out.fallen)
	if out.won:
		k.money += int(out.beaten * k.world.bandits.loot)
	Board.raided(k, job, out.won)
	game.world.spots.know(k)
	await game.result(spec.name, spec.done if out.won else Loc.t("taxta.uya_qaytdi"), before)


func _lost(job: Dictionary, number: int) -> void:
	var spec := Board.spec(k, job)
	if number != int(job.right):
		job.seen.append(number)
		await game.say(spec.name, [{"who": "", "text": spec.empty}])
		return
	await game.say(spec.name, [{"who": "", "text": spec.ask}])
	var well := await Play.run(game, "iz") == Play.GOOD
	var before := Tally.take(k)
	game.world.stage.dress("topilgan")
	Board.found(k, job, 1.0 if well else 0.5)
	await game.result(spec.name, spec.found if well else spec.late, before)


func _treasure(job: Dictionary) -> void:
	var spec := Board.spec(k, job)
	var i := await game.ask(spec.name, [{"who": "", "text": spec.ask}], [
		{"text": Loc.t("taxta.qaziyman"), "kind": ""}, {"text": Loc.t("keyinroq"), "kind": "TugmaKul"}])
	if i != 0:
		return
	var before := Tally.take(k)
	game.world.spots.drop()
	game.world.stage.dress("xazina")
	Board.found(k, job)
	await game.result(spec.name, spec.found, before)
	if job.trap:
		await game.say(spec.name, [{"who": "", "text": spec.trap}])
		Bandits.meet(k, int(job.size))
		await game.settle()


## Tells about every errand that is over, paid or broken off. Returns what the
## next report has to start from.
func report(before: Dictionary) -> Dictionary:
	await game.stops.lord.news()
	while not k.jobs_over.is_empty():
		var over: Array = k.jobs_over.pop_front()
		var spec := Board.spec(k, over[0])
		var slots := Board.slots(k, over[0])
		if over[1]:
			await game.result(spec.name, Loc.fill(spec.done, slots), before)
			before = Tally.take(k)
		else:
			await game.say(spec.name, [{"who": "", "text": Loc.t("taxta.buzildi_mehmon" if over[0].kind == "kuzatuv" and k.day <= int(over[0].until) else "taxta.buzildi")}])
	return before
