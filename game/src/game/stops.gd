class_name Stops
extends RefCounted
## What waits at the places on the way: villages that buy, the toll post, the
## ferry, the camp fire.

var game: Game
var k: Karvon
var trip: Journey
var world: World
var robbery: Robbery # falling upon others, and the gates that know of it
var lord: Lord # of a fort of his own
var band: Band # the other game
var _said := {} # camp lines already heard
var _heard := 0 # the day on which somebody told news


func _init(owner_game: Game) -> void:
	game = owner_game
	k = game.k
	trip = game.trip
	world = game.world
	robbery = Robbery.new(game)
	lord = Lord.new(game)
	band = Band.new(game)


## Everything the way can bring becomes a job in the game's queue, or a line at
## the bottom. Static: a lambda that held this object would keep the whole
## journey alive for ever, for it is held by the trip and holds it.
static func listen(game: Game) -> void:
	var trip := game.trip
	trip.found.connect(func(id: String) -> void: game.hud.note(Loc.t("topildi", {"joy": game.place_name(id)}), "xarita"))
	trip.came.connect(func(id: String) -> void: game.later(game.stops.at_place.bind(id)))
	trip.post_near.connect(func(id: String) -> void: game.later(game.stops.toll.bind(id)))
	trip.post_dodged.connect(func(_id: String, seen: bool) -> void:
		game.hud.note(Loc.t("post.tutildi" if seen else "post.otdi"), "tamga", not seen))
	trip.ferry_near.connect(func(id: String) -> void: game.later(game.stops.ferry.bind(id)))
	trip.closed.connect(func(_region: int) -> void: game.hud.note(Loc.t("yopiq_yer"), "xavf", false))
	trip.at_gate.connect(func(id: String) -> void: game.later(func() -> void:
		if Outlaw.on(game.k):
			game.stops.robbery.turn_back(id)
			game.hud.note(Loc.t("suho.darvoza"), "xavf", false)
		elif game.k.state == Karvon.State.ROAD and await game.stops.robbery.gate(id):
			await game.arrive(id)))
	trip.day_over.connect(game._day_over)
	trip.day_over.connect(func(out: Dictionary) -> void:
		for why: String in out.slow: # else the player only sees that the camels crawl
			game.hud.note(Loc.t("yol." + why), "suv" if why == "chanqoq" else "xavf", false))
	trip.sinks.connect(func() -> void: game.hud.note(Loc.t("yol.arava"), "xavf", false))


func stopped(what: String) -> void:
	if what == "suv":
		game.hud.note(Loc.t("suv_yol_bermadi"), "suv", false)
	elif what == "chegara":
		game.hud.note(Loc.t("chegara"), "xavf", false)


func at_place(id: String) -> void:
	if Outlaw.on(k):
		if band.at_home(id):
			await band.come()
		return
	var name := game.place_name(id)
	if k.world.map.wells.has(id):
		game.hud.note(Loc.t("suv_toldi", {"joy": name}), "suv")
	await call_at(id)


## Is there somebody at this place who wants something of the caravan?
func waits(id: String) -> bool:
	return k.asks.has(id) and k.day <= k.asks[id].until and k.cargo[k.asks[id].good] > 0 or not Story.open(k, id).is_empty() or lord.waits(id)


func call_at(id: String) -> void:
	if k.asks.has(id) and k.day <= k.asks[id].until:
		await _village(id)
	if k.world.qala.sites.has(id):
		await lord.come(id)
	else:
		await game.tale.scenes(id)


func _village(id: String) -> void:
	var a: Dictionary = k.asks[id]
	var good: String = k.world.goods[a.good].name.to_lower()
	var n := mini(a.units, k.cargo[a.good])
	if n < 1:
		game.hud.note(Loc.t("ovul.soraydi", {"joy": game.place_name(id), "n": a.units, "mol": good, "narx": a.price}), "buyurtma")
		return
	var i := await game.ask(game.place_name(id), [{"who": "", "text": Loc.t("ovul.taklif", {"n": a.units, "mol": good, "narx": a.price})}], [
		{"text": Loc.t("ovul.sotaman", {"n": n, "jami": Loc.number(n * int(a.price))}), "kind": "", "hint": Loc.t("ovul.foyda", {"n": Loc.signed(n * int(a.price) - Market.cost_of(k, a.good, n))})},
		{"text": Loc.t("yoq_rahmat"), "kind": "TugmaKul"}])
	if i == 0:
		Deals.sell_to_village(k, id)


## Somebody rides by. The first of a day who has come from afar tells what he
## has heard there; the others only greet.
func passer(kind: String) -> void:
	if Outlaw.on(k):
		return
	var spec: Dictionary = game.talk.yol[kind]
	var fresh: Array = News.hear(k, 1) if spec.has("xabar") and _heard != k.day else []
	var lines: Array = spec.salom
	var text: String = lines[randi() % lines.size()]
	if not fresh.is_empty():
		_heard = k.day
		text = "%s %s" % [spec.xabar[randi() % spec.xabar.size()], News.text(k, fresh[0])]
	Sound.play("tovush/qongiroq_kichik_1", 0.5)
	game.hud.note("%s: %s" % [spec.nom, text], "xabar" if not fresh.is_empty() else "tuya")


## The first gazelles and the first fox are something to tell at home.
func wild(kind: String) -> void:
	if not k.flags.get("korgan_" + kind):
		k.flags["korgan_" + kind] = true
		k.xp += 20
		game.hud.note(Loc.t("yovvoyi." + kind), "tuya", false)


## The gate opens: the town from above, longer when it is new.
func look_round(id: String) -> void:
	var seen := int(k.flags.get("kirgan_" + id, 0))
	k.flags["kirgan_" + id] = seen + 1
	var screen := ArrivalScreen.new(game, id, seen > 1)
	game.held = true
	game.open(screen)
	await screen.over
	game.close(screen)
	game.held = false
	game.hud.visible = false
	world.unlook()


func toll(id: String) -> void:
	if Outlaw.on(k):
		return
	var sum := Deals.toll(k)
	var caught: int = roundi((k.world.tamga.caught - k.world.skills.iztoparlik.dodge * k.skills.iztoparlik) * 100.0)
	var fine: int = roundi(k.cargo_value() * k.world.tamga.fine)
	var scene: bool = "1.2" in Story.open(k, id)
	var lines: Array = game.talk.quests["1.2"].say if scene else [{"who": "tamgachi", "text": Loc.t("post.soz", {"n": Loc.number(sum)})}]
	var i := await game.ask(game.place_name(id), lines, [
		{"text": Loc.t("post.tolayman", {"n": Loc.number(sum)}), "kind": "", "hint": Loc.t("post.qogoz", {"n": roundi(k.world.tamga.valid * (k.world.rep.receipt_longer if k.rank("hokim") >= 2 else 1.0))})},
		{"text": Loc.t("post.aylanaman"), "hint": Loc.t("post.xavf", {"p": caught, "n": Loc.number(fine)})}])
	var before := Tally.take(k)
	var end: String = ["tolash", "aylanish"][i]
	var text: String = k.world.story.quests["1.2"].ends[end].text if scene else Loc.t("post.muhr")
	if i == 0:
		Deals.pay_toll(k)
	elif not Deals.slip_past(k):
		text = Loc.t("post.tutildi")
	elif not scene:
		text = Loc.t("post.otdi")
	if scene:
		Story.start(k, "1.2")
		Story.finish(k, "1.2", end)
		game.tale.told.append("1.2")
	await game.result(game.place_name(id), text, before, game.talk.quests["1.2"].ends[end].say if scene else [])


func ferry(id: String) -> void:
	var fee := 0
	for road: String in k.world.map.roads:
		if k.world.map.roads[road].get("post") == id:
			fee = int(k.world.map.roads[road].get("fee", 0))
	var word := "kema.sir" if Journey.FERRIES[id] == "sirdaryo" else ("kema.tekin" if fee == 0 else "kema.haq")
	var i := await game.ask(game.place_name(id), [{"who": "kemachi" if word == "kema.tekin" else "", "text": Loc.t(word, {"n": fee})}], [
		{"text": Loc.t("kema.otaman"), "kind": ""}, {"text": Loc.t("kema.yoq"), "kind": "TugmaKul"}])
	if i != 0:
		return
	Effects.pay(k, fee)
	var there := trip.other_bank(id, world.ground)
	world.put(there, (there - world.rider.place).angle())
	trip.pos = there


## Ahead on the horse, while the caravan waits: who sits behind the next hill?
func scout() -> void:
	if not Scout.may(k) or game.busy or game.trip.asked:
		return
	game.later(func() -> void:
		var title := Loc.t("razvedka.nom")
		var before := Tally.take(k)
		var size := Scout.look(k, game.trip.pos)
		var how := await Play.run(game, "razvedka")
		game.save()
		if k.trip.get("noticed"):
			k.trip.erase("noticed")
			Bandits.meet(k, size)
			k.trip.lurk = 0
			await game.say(title, [{"who": "", "text": Loc.t("razvedka.sezdi")}])
			await game.settle()
		elif how != Play.GOOD:
			k.trip.erase("scouted") # saw nothing: the evening is as open as ever
			k.trip.scouted_at = k.day
			game.hud.note(Loc.t("razvedka.bilmadi"), "xavf", false)
		elif size == 0:
			k.xp += 15
			game.hud.note(Loc.t("razvedka.toza"), "ot")
		else:
			var i := await game.ask(title, [{"who": "", "text": Loc.t("razvedka.kordi", {"n": size})}], [
				{"text": Loc.t("razvedka.bosaman"), "kind": "", "hint": Loc.t("razvedka.bosaman_izoh", {"p": roundi(k.world.bandits.surprise * 100.0)})},
				{"text": Loc.t("razvedka.aylanaman"), "kind": "TugmaNil", "hint": Loc.t("razvedka.aylanaman_izoh")},
				{"text": Loc.t("razvedka.kutaman"), "kind": "TugmaKul", "hint": Loc.t("qaroqchi.saf_izoh", {"p": roundi(k.world.bandits.brace * 100.0)})}])
			if i == 0:
				await _fall_upon(title, before)
			elif i == 1:
				Scout.go_round(k)
				await game.result(title, Loc.t("razvedka.aylandi"), before)
			else:
				Scout.meet(k, false)
				await game.settle())


func _fall_upon(title: String, before: Dictionary) -> void:
	Scout.meet(k, true)
	var place := world.rider.place + Vector2.from_angle(world.rider.heading) * 22.0
	var out := await Fight.battle(game, k.gang.size, "", place)
	var won: bool = out.won
	if out.fought:
		Bandits.battle_over(k, out)
	else:
		won = Bandits.fight(k)
	await game.result(title, Loc.t("razvedka.bosdi" if won else "razvedka.boldi"), before)


## The fire is lit: the rest of the day and the night go by.
func camp() -> void:
	if k.state != Karvon.State.ROAD or game.busy:
		return
	game.later(func() -> void:
		var clock := world.clock
		if clock.time < Clock.LIGHT:
			clock.time = Clock.LIGHT - 0.01
			clock.step(0.02) # the evening, with everything it brings
		var all: Array = game.talk.camp if not Outlaw.on(k) else game.talk.camp_suho
		var lines: Array = all.filter(func(line: Dictionary) -> bool:
			return (not line.has("need") or k.flags.get(line.need)) and not _said.has(line.text))
		if lines.is_empty():
			_said.clear()
			lines = all.filter(func(line: Dictionary) -> bool: return not line.has("need"))
		var line: Dictionary = lines[randi() % lines.size()]
		_said[line.text] = true
		game.at_fire = true
		world.caravan.rest(true)
		world.stage.camp(game.crew() + ([[k.guide.who, game.model(k.guide.who)]] if Beasts.has_guide(k) else []))
		await game.say(Loc.t("gulxan"), [line])
		game.at_fire = false
		world.caravan.rest(false)
		game.later(func() -> void:
			if k.state == Karvon.State.ROAD:
				clock.step(Clock.DAY - clock.time + 0.5)
				game.hud.note(Loc.t("tong", {"n": k.day}), "kun")
				game.save()))
