class_name Robbery
extends RefCounted
## Falling upon others on the road, as the player sees it: what they carry is
## said before, and what it has cost waits at the next gate. Rules: core/raid.gd.

const NEAR := 32.0 # metres to the party
const TURNED := 150.0 # so far before the gate he stands again

var game: Game
var k: Karvon


func _init(owner_game: Game) -> void:
	game = owner_game
	k = game.k


## Somebody worth it is passing now.
func may() -> bool:
	var party := game.world.traffic.now
	return not party.is_empty() and not game.busy and game.windows.is_empty() and Raid.may(k, party.kind) \
			and party.at.distance_to(game.world.rider.place) < NEAR


func ask() -> void:
	if not may():
		return
	var kind: String = game.world.traffic.now.kind
	var spot: Vector2 = game.world.traffic.now.at
	if Outlaw.on(k):
		game.later(game.stops.band.passing.bind(kind, spot))
		return
	game.later(func() -> void:
		var party := Raid.look(k, kind)
		var title: String = game.talk.yol[kind].nom
		var things: Array = party.goods.keys().map(func(good: String) -> String:
			return Loc.t("talon.mol", {"n": party.goods[good], "mol": k.world.goods[good].name.to_lower()}))
		var lines := [{"who": "", "text": Loc.t("talon.yuki", {"nima": ", ".join(things), "narx": Loc.number(party.value)})},
			{"who": "", "text": Loc.t("talon.soqchi", {"n": party.guards, "p": roundi(Raid.chance(k, party) * 100.0)}) if party.guards > 0 else Loc.t("talon.soqchisiz")}]
		if party.sealed:
			lines.append({"who": "", "text": Loc.t("talon.muhrli")})
		elif party.poor:
			lines.append({"who": "", "text": Loc.t("talon.kambagal")})
		if not k.flags.get("talagan"):
			lines.append({"who": "xolmat", "text": Loc.t("talon.xolmat"), "need": "xolmat"})
		var worse := roundi(Raid.book(k).infamy_poor if party.poor else Raid.book(k).infamy + Raid.book(k).infamy_guard * party.guards)
		var i := await game.ask(title, lines, [
			{"text": Loc.t("talon.otkaz"), "kind": ""},
			{"text": Loc.t("talon.hujum"), "kind": "TugmaKul", "picture": "xavf_oq", "hint": Loc.t("talon.hujum_izoh", {"n": worse, "jami": roundi(k.infamy)})}])
		if i == 1:
			await _fall_upon(title, party, spot))


func _fall_upon(title: String, party: Dictionary, spot: Vector2) -> void:
	var before := Tally.take(k)
	game.world.traffic._send_home()
	var won := true
	if party.guards > 0:
		var out := await Fight.battle(game, party.guards, "", spot, "karvon")
		won = out.won if out.fought else k.rng.randf() < Raid.chance(k, party)
		if out.fought:
			Bandits.hurt_men(k, out.fallen)
		elif not won:
			Bandits.hurt_men(k, ceili(k.guards * 0.4))
	if won:
		Raid.won(k, party)
	else:
		Raid.lost(k, party)
	var text := Loc.t("talon.oldik" if won else "talon.yengildik") if not party.poor else Loc.t("talon.uyat")
	var more: Array = [{"who": "", "text": Loc.t("talon.nom_chiqdi", {"n": roundi(k.infamy)})}]
	await game.result(title, text, before, more)
	game.save()


## So far from the gate that he would have to come again.
func turn_back(id: String) -> void:
	var middle: Vector2 = k.world.map.places[id].pos
	var way := middle.direction_to(game.world.rider.place)
	game.stand_on_road(middle + way * TURNED, way.angle())
	game.trip.move(game.world.rider.place)


## Before a town whose guards know his name. Returns true if he is let in.
## `far`: he comes over the map and cannot turn round any more.
func gate(id: String, far := false) -> bool:
	if not Raid.gate_shut(k):
		return true
	var name := game.place_name(id)
	var choices: Array = [
		{"text": Loc.t("talon.jarima", {"n": Loc.number(Raid.fine(k))}), "kind": "", "hint": Loc.t("talon.jarima_izoh")},
		{"text": Loc.t("talon.kechasi"), "kind": "TugmaNil", "hint": Loc.t("ehtimol", {"p": roundi(Raid.sneak_chance(k) * 100.0)}) + ". " + Loc.t("talon.kechasi_izoh")}]
	if not far:
		choices.append({"text": Loc.t("talon.ketaman"), "kind": "TugmaKul"})
	var i := await game.ask(name, [{"who": "tamgachi", "text": Loc.t("talon.darvoza")}], choices)
	var before := Tally.take(k)
	if i == 1:
		var well := Raid.sneak(k)
		await game.result(name, Loc.t("talon.kirdik" if well else "talon.tutildik"), before)
	elif i == 2:
		turn_back(id)
		return false
	else:
		Raid.pay_fine(k)
		await game.result(name, Loc.t("talon.toladik"), before)
	return true
