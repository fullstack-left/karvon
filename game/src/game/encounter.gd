class_name Encounter
extends RefCounted
## Bandits and events as conversations. The rules say what is possible and how
## likely it is; the player sees the same numbers before he chooses.

const HURRY := 10.0 # seconds while the dust comes nearer
const HURRY_SCOUT := 30.0 # with Oyto'ldi

var game: Game
var k: Karvon


func _init(owner_game: Game) -> void:
	game = owner_game
	k = game.k


# --- events -----------------------------------------------------------------

func event() -> void:
	if k.event.has("offer"):
		await _offer()
		return
	var spec: Dictionary = k.world.event_list[k.event.id]
	game.world.stage.dress(k.event.id)
	if Scenery.book()[k.event.id].has("ovoz"):
		Sound.play("tovush/" + Scenery.book()[k.event.id].ovoz, 0.8)
	if spec.get("storm"):
		game.world.storm.blow(12.0)
	var options := Events.choices(k)
	var choices: Array = []
	for i in options.size():
		var c: Dictionary = {} if spec.has("quiz") else spec.choices[i]
		choices.append({
			"text": options[i].text, "open": options[i].open, "kind": "" if i == 0 else "TugmaNil",
			"hint": Loc.t("ehtimol", {"p": roundi(clampf(Events.chance(k, c), 0.0, 1.0) * 100.0)}) if c.has("p") else ""})
	var i := await game.ask(spec.name, [{"who": "", "text": Events.text(k)}], choices)
	var before := Tally.take(k)
	var text := Events.choose(k, i)
	await game.result(spec.name, text, before)


## A merchant on the road sells cheaply.
func _offer() -> void:
	var o: Dictionary = k.event.offer
	game.world.stage.dress("taklif")
	var spec: Dictionary = k.world.goods[o.good]
	var cost := roundi(spec.price * (1.0 - o.cut))
	var room := int((k.capacity() - k.load_weight()) / spec.weight)
	var n := mini(o.units, mini(room, int(k.money / float(cost))))
	var i := await game.ask(Loc.t("taklif.nom"), [{"who": "", "text": Loc.t("taklif.soz", {"n": o.units, "mol": spec.name.to_lower(), "narx": cost, "odatda": int(spec.price)})}], [
		{"text": Loc.t("taklif.olaman", {"n": n, "jami": Loc.number(n * cost)}), "open": n > 0, "kind": ""},
		{"text": Loc.t("yoq_rahmat"), "kind": "TugmaKul"}])
	Events.take_offer(k, n if i == 0 else 0)


# --- bandits ----------------------------------------------------------------

func bandits() -> void:
	var boss: String = k.gang.boss
	var words := _words(boss)
	var before := Tally.take(k)
	var name: String = k.world.story.bosses[boss].name if boss != "" else Loc.t("qaroqchi.nom")
	if k.state == Karvon.State.WARNING:
		game.world.stage.horizon(k.gang.size)
		var i := await game.ask(Loc.t("qaroqchi.chang", {"n": k.gang.size}), [{"who": "", "text": words.warning}], [
			{"text": Loc.t("qaroqchi.saf"), "kind": "", "hint": Loc.t("qaroqchi.saf_izoh", {"p": roundi(k.world.bandits.brace * 100.0)})},
			{"text": Loc.t("qaroqchi.aylan"), "hint": Loc.t("qaroqchi.aylan_izoh", {"p": roundi(Bandits.dodge_chance(k) * 100.0)})},
		], [], HURRY_SCOUT if k.flags.get("oytoldi") else HURRY)
		if i == 0:
			Bandits.brace(k)
		elif i < 0:
			k.state = Karvon.State.BANDITS # stood and stared
		elif Bandits.dodge(k):
			await game.result(name, Loc.t("qaroqchi.aylandi"), before)
			return
		else:
			await game.say(name, [{"who": "", "text": Loc.t("qaroqchi.tutildi")}])
	var said: Array = words.say
	if k.state == Karvon.State.BANDITS:
		game.world.stage.block(k.gang.size, game.model(boss if boss != "" else "qaroqchi"))
	while k.state == Karvon.State.BANDITS:
		var options := _options()
		var i := await game.ask("%s: %s" % [name, Loc.t("odam", {"n": k.gang.size})], said, options)
		said = [{"who": "", "text": Loc.t("qaroqchi.kutyapti")}]
		match options[maxi(i, 0)].id:
			"tolash":
				Bandits.pay(k)
				await game.result(name, words.paid, before)
			"gap":
				var well := Bandits.talk(k)
				said = [{"who": "", "text": Loc.t("qaroqchi.yarmi" if well else "qaroqchi.unamadi")}]
			"qoch":
				if Bandits.flee(k):
					await game.result(name, words.fled, before)
				else:
					said = [{"who": "", "text": Loc.t("qaroqchi.quvdi")}]
			"jang":
				var out := await Fight.battle(game, k.gang.size, game.model(boss) if boss != "" else "")
				var won: bool = out.won
				if out.fought:
					Bandits.battle_over(k, out)
				else:
					won = Bandits.fight(k)
				await game.result(name, words.won if won else words.lost, before)
			"topshir":
				var won := await Fight.quick(game, k.guards, Bandits.fight.bind(k))
				await game.result(name, words.won if won else words.lost, before)


func _options() -> Array:
	var list: Array = [{
		"id": "jang", "text": Loc.t("qaroqchi.jang"), "kind": "", "picture": "xavf_oq",
		"hint": Loc.t("qaroqchi.jang_izoh", {"n": k.guards}),
	}, {
		"id": "topshir", "text": Loc.t("qaroqchi.topshir"), "picture": "qoriqchi_oq", "open": k.guards > 0,
		"hint": Loc.t("ehtimol", {"p": roundi(Bandits.win_chance(k) * 100.0)}),
	}, {
		"id": "tolash", "text": Loc.t("qaroqchi.tolash", {"n": Loc.number(Bandits.ransom(k))}), "picture": "tanga_oq",
		"hint": Loc.t("qaroqchi.mol_bilan") if k.money < Bandits.ransom(k) else "",
	}]
	if not k.gang.fled:
		var drop := Bandits.ballast(k)
		var things: Array = drop.keys().map(func(good: String) -> String:
			return "%d %s" % [drop[good], k.world.goods[good].name.to_lower()])
		list.append({
			"id": "qoch", "text": Loc.t("qaroqchi.qoch"), "kind": "TugmaKul",
			"hint": Loc.t("ehtimol", {"p": roundi(Bandits.flee_chance(k) * 100.0)})
				+ (". " + Loc.t("qaroqchi.tashlaysan", {"nima": ", ".join(things)}) if not things.is_empty() else ""),
		})
	if k.rank("qaroqchi") >= 1 and not k.gang.talked:
		list.append({
			"id": "gap", "text": Loc.t("qaroqchi.gap"), "kind": "TugmaYashil",
			"hint": Loc.t("qaroqchi.gap_izoh", {"p": 100 if k.rank("qaroqchi") >= 2 else 50}),
		})
	return list


## The lines of a chief, or one of the four sets for nameless riders.
func _words(boss: String) -> Dictionary:
	var all: Dictionary = game.talk.bosses[boss]
	if boss != "":
		return all
	var i := randi() % 4
	var out := {}
	for what: String in all:
		out[what] = all[what][i]
	return out
