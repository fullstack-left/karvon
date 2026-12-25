class_name Band
extends RefCounted
## Suho's days as the player sees them: the den and its fire, the ride to a
## caravan that rests by the road, the ambush, the amir's horsemen. The rules
## are in core/outlaw.gd, the story in the quests R1 to R8.

const HOLD := 24.0 # metres: here he raises his hand and the men lie down

var game: Game
var k: Karvon


func _init(owner_game: Game) -> void:
	game = owner_game
	k = game.k


## From the menu: a new summer. The old one is lost.
static func start(game: Game) -> void:
	var k := Outlaw.begin(game.data, randi())
	var spot := _before_den(k)
	game._begin(k, {"place": spot[0], "way": spot[1], "time": 58.0})
	game.hud.visible = true
	game.touch.visible = true
	game.world.clock.day = k.day
	game.world.put(spot[0], spot[1])
	game.trip.resume(spot[0])
	game.muster()
	game.later(func() -> void:
		game.stops.band.ride()
		await game.say("", [{"who": "", "text": Loc.t("suho.kirish")}])
		await game.stops.band.come())


## Twenty paces before the tents: [place, way].
static func _before_den(k: Karvon) -> Array:
	var way := deg_to_rad(float(Plan.all().places[Outlaw.home(k)].way)) + PI / 2.0
	return [k.world.map.places[Outlaw.home(k)].pos - Vector2.from_angle(way) * 16.0, way]


static func faces() -> Array:
	return ["qaroqchi_2", "qaroqchi"]


## Horses in front, the pack animals behind, laden as they are.
static func animals(k: Karvon) -> Array:
	var line := []
	for i in mini(k.guards - 1, 6):
		line.append([["ot_saman", "ot_jiyron", "ot_qora"][i % 3], false])
	var full := ceili(k.fullness() * k.camels)
	for i in mini(k.camels, 6):
		line.append([["toq", "oddiy"][i % 2], i < full])
	return line


static func people(k: Karvon) -> Array:
	var list := [["suho", "qaroqchi_2"], ["mizar", "qaroqchi"]]
	for i in mini(k.guards - 2, 5):
		list.append(["", faces()[i % 2]])
	return list


## The rope over the screen shows no road; others travel on the nearest one.
func ride() -> void:
	game.hud.road = ""
	game.world.know(k)
	var here := game.world.rider.place
	var best := ""
	var least := INF
	for r: String in k.world.map.roads:
		var far: float = Land.nearest(k.world.map.roads[r].line, here).far
		if far < least:
			least = far
			best = r
	if game.world.traffic.line != k.world.map.roads[best].line:
		game.world.traffic.start(k.world.map.roads[best].line)


# --- the den ----------------------------------------------------------------

func at_home(id: String) -> bool:
	return id == Outlaw.home(k)


func come() -> void:
	if k.outlaw.storm:
		await _storm()
	await _left()
	for id: String in Story.open(k, "uya"):
		if id == "R6":
			continue # that night begins with a ride, see forty()
		await game.tale.quest(id)
		if not k.quests.get(id, {}).get("done", false):
			break
	if "R6" in Story.open(k, "uya"):
		await forty()
	Outlaw.listen(k)
	await look()
	game.save()


func look() -> void:
	var screen := DenScreen.new(game)
	game.held = true
	game.open(screen)
	await screen.closed
	game.held = false
	game.world.unlook()
	game.muster()
	game.world.know(k)


## Who has gone in the night is told once.
func _left() -> void:
	var n := int(k.outlaw.get("left", 0))
	if n > 0:
		k.outlaw.left = 0
		await game.say(Loc.t("suho.uya"), [{"who": "mizar", "text": Loc.t("suho.ketishdi", {"n": n})}])


# --- the ambush ---------------------------------------------------------------

## A caravan at rest (a job of kind "talon").
func ambush(job: Dictionary, pos: Vector2) -> void:
	var night: bool = game.world.clock.time > Clock.LIGHT
	var sleepy := Outlaw.awake(k, job, night)
	var lines := [{"who": "", "text": Loc.t("suho.koramiz_tun" if night else "suho.koramiz")}, _load(job)]
	if job.poor:
		lines.append({"who": "mizar", "text": Loc.t("suho.muhrsiz")})
	var choices: Array = [{"text": Loc.t("suho.pistirma"), "kind": "", "picture": "xavf_oq", "hint": Loc.t("suho.pistirma_izoh", {"n": sleepy, "p": roundi(Outlaw.chance(k, sleepy) * 100.0)}) if job.guards > 0 else Loc.t("talon.soqchisiz")}]
	if job.guards > 0:
		choices.append({"text": Loc.t("suho.qorqit"), "kind": "TugmaNil", "hint": Loc.t("suho.qorqit_izoh", {"p": roundi(Outlaw.scare_chance(k, job) * 100.0)})})
	choices.append({"text": Loc.t("suho.otkaz"), "kind": "TugmaKul"})
	var i := await game.ask(Loc.t("suho." + job.party), lines, choices)
	if i == choices.size() - 1:
		return
	var before := Tally.take(k)
	if i == 1:
		if k.rng.randf() < Outlaw.scare_chance(k, job):
			Outlaw.won(k, job, float(Outlaw.book(k).scare_part))
			await _told(job, "suho.qorqdi", before)
			return
		sleepy = int(job.guards)
		await game.say(Loc.t("suho." + job.party), [{"who": "", "text": Loc.t("suho.qorqmadi")}])
	await strike(job, sleepy, pos, before)


## One that passes on the road: everybody on it is awake.
func passing(kind: String, spot: Vector2) -> void:
	var job := Outlaw.look(k, {"karvon": "savdogar", "arava": "tuzchi", "dehqon": "kambagal"}[kind])
	job.party = {"karvon": "savdogar", "arava": "tuzchi", "dehqon": "kambagal"}[kind]
	var lines := [_load(job)]
	if job.poor:
		lines.append({"who": "mizar", "text": Loc.t("suho.muhrsiz")})
	var i := await game.ask(Loc.t("suho." + job.party), lines, [
		{"text": Loc.t("talon.hujum"), "kind": "", "picture": "xavf_oq", "hint": Loc.t("suho.pistirma_izoh", {"n": job.guards, "p": roundi(Outlaw.chance(k, job.guards) * 100.0)}) if job.guards > 0 else Loc.t("talon.soqchisiz")},
		{"text": Loc.t("suho.otkaz"), "kind": "TugmaKul"}])
	if i != 0:
		return
	game.world.traffic._send_home()
	k.flags.talon_kun = k.day
	await strike(job, int(job.guards), spot, Tally.take(k))


func _load(job: Dictionary) -> Dictionary:
	var good: String = job.goods.keys()[0]
	return {"who": "", "text": Loc.t("suho.yuki", {"n": job.goods[good], "mol": k.world.goods[good].name.to_lower(), "narx": Loc.number(job.value), "k": job.guards})}


func strike(job: Dictionary, awake: int, pos: Vector2, before: Dictionary) -> void:
	game.world.spots.drop()
	var well := true
	if awake > 0:
		var out := await Fight.battle(game, awake, "", pos, "karvon")
		well = out.won if out.fought else k.rng.randf() < Outlaw.chance(k, awake)
		Outlaw.hurt(k, out.fallen if out.fought else (ceili(awake * 0.2) if well else ceili(k.guards * 0.3)))
	if well:
		Outlaw.won(k, job)
	else:
		Outlaw.lost(k, job)
	await _told(job, "suho.uyat" if job.poor else ("suho.oldik" if well else "suho.yengildik"), before)


func _told(job: Dictionary, key: String, before: Dictionary) -> void:
	var o := k.outlaw
	await game.result(Loc.t("suho." + job.party), Loc.t(key), before, [{"who": "", "text": Loc.t("suho.hisob", {"a": roundi(o.loyalty), "b": roundi(o.fear), "c": roundi(o.hunt)})}])
	game.world.know(k)
	game.muster()
	game.save()


# --- the night, and the amir's men --------------------------------------------

func evening() -> void:
	for job: Dictionary in k.jobs.duplicate():
		if job.kind == "talon" and k.day > int(job.until):
			k.jobs.erase(job)
			game.hud.note(Loc.t("suho.ketib_qoldi"), "tuya", false)
	k.jobs_over.clear()
	game.world.know(k)
	ride()
	if int(k.outlaw.patrol) > 0:
		await _patrol(int(k.outlaw.patrol))
	elif k.outlaw.storm:
		if game.world.rider.place.distance_to(k.world.map.places[Outlaw.home(k)].pos) < 220.0:
			await _storm()
		else:
			game.hud.note(Loc.t("suho.uyaga_shoshil"), "xavf", false)
	for id: String in Story.open(k, "yol"):
		await game.tale.quest(id)


func _patrol(size: int) -> void:
	k.outlaw.patrol = 0
	Sound.play("tovush/shox", 0.8)
	var toll := size * 45
	var i := await game.ask(Loc.t("suho.navkar"), [{"who": "", "text": Loc.t("suho.navkar_soz", {"n": size})}], [
		{"text": Loc.t("suho.urushamiz"), "kind": "", "hint": Loc.t("ehtimol", {"p": roundi(Outlaw.chance(k, size) * 100.0)})},
		{"text": Loc.t("suho.qochamiz"), "kind": "TugmaNil", "hint": Loc.t("suho.qochamiz_izoh")},
		{"text": Loc.t("suho.pora", {"n": Loc.number(toll)}), "kind": "TugmaKul", "open": k.money >= toll}])
	var before := Tally.take(k)
	if i == 2:
		k.money -= toll
		k.outlaw.hunt = maxf(0.0, k.outlaw.hunt - 10.0)
		await game.result(Loc.t("suho.navkar"), Loc.t("suho.pora_oldi"), before)
		return
	if i == 1:
		Effects.lose_cargo(k, 0.35)
		await game.result(Loc.t("suho.navkar"), Loc.t("suho.qochdik"), before)
		return
	var place := game.world.rider.place + Vector2.from_angle(game.world.rider.heading) * 22.0
	var out := await Fight.battle(game, size, "", place, "navkar")
	var well: bool = out.won if out.fought else k.rng.randf() < Outlaw.chance(k, size)
	Outlaw.hurt(k, out.fallen if out.fought else ceili(k.guards * (0.1 if well else 0.3)))
	if well:
		Outlaw.gain(k, {"fear": 6, "hunt": 4, "loyalty": 4})
	else:
		Effects.lose_cargo(k, 0.6)
		Outlaw.gain(k, {"loyalty": -8, "hunt": -12})
	await game.result(Loc.t("suho.navkar"), Loc.t("suho.navkar_yengdik" if well else "suho.navkar_yengildik"), before)


func _storm() -> void:
	var size := Outlaw.storm_size(k)
	await game.ask(Loc.t("suho.uya"), [{"who": "mizar", "text": Loc.t("suho.bosishdi", {"n": size})}], [
		{"text": Loc.t("suho.turamiz"), "kind": "", "hint": Loc.t("ehtimol", {"p": roundi(Outlaw.chance(k, size) * 100.0)})}])
	var before := Tally.take(k)
	var middle: Vector2 = k.world.map.places[Outlaw.home(k)].pos
	game.stand_on_road(middle + Vector2.from_angle(-0.6) * 40.0, -0.6 + PI)
	var out := await Fight.battle(game, size, "", middle + Vector2.from_angle(-0.6) * 64.0, "navkar")
	var well: bool = out.won if out.fought else k.rng.randf() < Outlaw.chance(k, size)
	Outlaw.hurt(k, out.fallen if out.fought else ceili(k.guards * (0.15 if well else 0.4)))
	Outlaw.stormed(k, well)
	await game.result(Loc.t("suho.uya"), Loc.t("suho.uya_turdi" if well else "suho.uya_yondi"), before)


# --- the night of the forty camels ----------------------------------------------

## R6: the ride through the storm, swords with the caravan's guards, and then
## the chests. R7 follows at once.
func forty() -> void:
	var words: Dictionary = game.talk.quests.R6
	var title: String = k.world.story.quests.R6.title
	var i := await game.ask(title, words.say, [
		{"text": Loc.t("suho.boramiz"), "kind": "", "hint": Loc.t("suho.boramiz_izoh")}, {"text": Loc.t("keyinroq"), "kind": "TugmaKul"}])
	if i != 0:
		return
	var world := game.world
	Story.start(k, "R6")
	var valley: Vector2 = k.world.map.places.qirq_tuya.pos
	var back := [world.rider.place, world.rider.heading]
	game.stand_on_road(valley + Vector2(-60, -30), 0.5)
	world.edge_storm = 0.8
	world.show_hour(92.0)
	await game.say(title, words.ride)
	var before := Tally.take(k)
	var out := await Fight.battle(game, 12, "rustam", valley, "karvon")
	Outlaw.hurt(k, out.fallen if out.fought else 2)
	world.edge_storm = 0.8
	world.show_hour(92.0)
	var well: bool = out.won or not out.fought
	var text := Story.finish(k, "R6", "ochdik" if well else "otdi")
	await game.result(title, text, before, words.ends[k.quests.R6.end].say)
	await game.tale.quest("R7")
	world.edge_storm = 0.0
	world.show_hour(-1.0)
	game.stand_on_road(back[0], back[1])
