class_name Lord
extends RefCounted
## The player as the lord of a fort: he founds it at one of three places, looks
## after it when he comes by, hears of it wherever he is, and leads its men on
## the wall when he can be there in time. Rules: core/fort.gd.

var game: Game
var k: Karvon


func _init(owner_game: Game) -> void:
	game = owner_game
	k = game.k
	game.world.forts.know(k)


func waits(id: String) -> bool:
	return Fort.at(k, id) or Fort.may_found(k, id)


## The caravan has come to this place.
func come(id: String) -> void:
	if not k.world.qala.sites.has(id):
		return
	if Fort.may_found(k, id):
		await _found(id)
	if not Fort.at(k, id):
		if k.flags.has("qala_hujjat") and not Fort.on(k):
			game.hud.note(Loc.t("mulk.martaba_kerak", {"nom": k.world.mulk.titles[int(k.world.qala.title)].name}), "tamga", false)
		return
	k.water = k.water_room()
	await news()
	if Fort.threat(k) >= 0:
		await _wait_for_them()
	await game.tale.scenes(id)
	if k.state == Karvon.State.ROAD:
		await look()
	game.save()


## The window of the fort, until it is closed.
func look() -> void:
	var screen := QalaScreen.new(game)
	game.held = true
	game.open(screen)
	await screen.closed
	game.held = false
	game.world.unlook()


func _found(id: String) -> void:
	var price := int(k.world.qala.steps[0].price)
	game.held = true
	game.world.forts.show_gate(id)
	var i := await game.ask(game.place_name(id), [{"who": "", "text": Loc.t("qala.ornashuv")}, {"who": "", "text": k.world.qala.sites[id].text}], [
		{"text": Loc.t("qala.asos", {"n": Loc.number(price)}), "kind": "TugmaSariq", "open": k.money >= price, "hint": Loc.t("qala.asos_izoh")},
		{"text": Loc.t("keyinroq"), "kind": "TugmaKul"}])
	var before := Tally.take(k)
	if i == 0 and Fort.found(k, id):
		Sound.play("tovush/shox")
		game.world.forts.know(k)
		game.world.forts.show_gate(id)
		await game.result(game.place_name(id), Loc.t("qala.asos_solindi"), before)
	game.held = false
	game.world.unlook()


# --- what is heard of it ----------------------------------------------------

func news() -> void:
	for n: Dictionary in Fort.news(k):
		var name := game.place_name(k.fort.site)
		if n.what == "xavf":
			await _messenger(name, n.slots)
		elif n.what in ["himoya", "talandi"]:
			Sound.play("tovush/shox" if n.what == "himoya" else "tovush/bori", 0.7)
			await game.say(name, [{"who": "", "text": Loc.t("qala." + n.what, n.slots)}])
		else:
			game.hud.note("%s: %s" % [name, Loc.t("qala." + n.what, n.slots)], "tuya" if n.what == "oila" else "xavf", n.what == "oila")


## Days on a fast horse from here to the fort.
func gallop() -> int:
	var here: Vector2 = game.world.rider.place if k.state != Karvon.State.TOWN else k.world.map.places[k.city].pos
	return ceili(here.distance_to(k.world.map.places[k.fort.site].pos) / float(k.world.qala.gallop))


func _messenger(name: String, slots: Dictionary) -> void:
	var days := gallop()
	var near := days <= int(k.world.qala.warn)
	var choices: Array = [{"text": Loc.t("qala.ishonaman"), "kind": "TugmaKul", "hint": Loc.t("ehtimol", {"p": slots.p})}]
	if near:
		choices.push_front({"text": Loc.t("qala.chopaman"), "kind": "", "hint": Loc.t("qala.chopaman_izoh", {"n": days})})
	var i := await game.ask(name, [{"who": "", "text": Loc.t("qala.xavf", slots)}] + ([] if near else [{"who": "", "text": Loc.t("qala.uzoq")}]), choices)
	if near and i == 0:
		await defend(mini(k.guards, 3))
		for d in days:
			Road.wait_day(k)


## He is here before they are.
func _wait_for_them() -> void:
	var name := game.place_name(k.fort.site)
	var i := await game.ask(name, [{"who": "", "text": Loc.t("qala.kelyapti", {"n": Fort.raid_size(k), "kun": Fort.threat(k)})}], [
		{"text": Loc.t("qala.kutaman"), "kind": "", "hint": Loc.t("ehtimol", {"p": roundi(Fort.chance(k, k.guards * 1.5) * 100.0)})},
		{"text": Loc.t("qala.ketaman"), "kind": "TugmaKul", "hint": Loc.t("ehtimol", {"p": roundi(Fort.chance(k) * 100.0)})}])
	if i == 0:
		var days := maxi(0, Fort.threat(k))
		await defend(k.guards)
		for d in days:
			Road.wait_day(k)


## On the wall, with those of his men who are with him and all who stand there.
func defend(men: int) -> void:
	var world := game.world
	var back := [world.rider.place, world.rider.heading]
	var in_town := k.state == Karvon.State.TOWN
	var before := Tally.take(k)
	var own := k.guards
	var theirs := Fort.hands(k, "soqchi")
	var gate := world.forts.before(k.fort.site, 40.0)
	world.forts.know(k)
	game.stand_on_road(gate[0], gate[1] + PI)
	k.guards = men + theirs
	var out := await Fight.battle(game, Fort.raid_size(k), "", gate[0], "qala", maxi(0, int(k.fort.step) - 2))
	k.guards = own
	var won: bool = out.won if out.fought else k.rng.randf() < Fort.chance(k, men * 1.5)
	if out.fought and men > 0:
		Bandits.hurt_men(k, roundi(float(out.fallen) * men / (men + theirs)))
	Fort.over(k, won)
	if in_town:
		game.come_to_town()
	else:
		game.stand_on_road(back[0], back[1])
	var said: Array = Fort.news(k)
	await game.result(game.place_name(k.fort.site), Loc.t("qala." + said[-1].what, said[-1].slots), before)
	game.save()
