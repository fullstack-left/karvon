class_name Tally
extends RefCounted
## What a choice has changed, for the player to read: {picture, text, good}.
## It compares two moments, so no rule has to report anything.

const PICTURES := {"savdogar": "tarozi", "kochmanchi": "tuya", "hokim": "tamga", "qaroqchi": "xavf"}


static func take(k: Karvon) -> Dictionary:
	return {
		"money": k.money, "camels": k.camels, "guards": k.guards, "beasts": k.beasts.duplicate(), "skins": k.skins, "water": k.water, "day": k.day,
		"xp": k.xp, "cargo": k.cargo.duplicate(), "rep": k.rep.duplicate(), "clues": k.clues.size(),
		"outlaw": [k.outlaw.loyalty, k.outlaw.fear, k.outlaw.hunt] if Outlaw.on(k) else [0.0, 0.0, 0.0],
		"debt": k.flags.get("qarz", 0), "places": k.places.size(), "freight": k.freight.get("lost", 0.0),
	}


static func changes(k: Karvon, before: Dictionary) -> Array:
	var now := take(k)
	var list := []
	for what: Array in [["money", "tanga"], ["camels", "tuya"], ["guards", "qoriqchi"], ["skins", "suv"]]:
		var d: int = now[what[0]] - before[what[0]]
		if d != 0:
			_add(list, what[1], Loc.t("ozgarish." + what[0], {"n": Loc.signed(d)}), d > 0)
	for kind: String in now.beasts:
		var d: int = now.beasts[kind] - before.beasts[kind]
		if d != 0:
			_add(list, kind, "%s %s" % [Loc.signed(d), Loc.letters(k.world.beasts[kind].name.to_lower())], d > 0)
	for good: String in now.cargo:
		var d: int = now.cargo[good] - before.cargo[good]
		if d != 0:
			_add(list, good, "%s %s" % [Loc.signed(d), Loc.letters(k.world.goods[good].name.to_lower())], d > 0)
	if now.water != before.water and now.skins == before.skins:
		_add(list, "suv", Loc.t("ozgarish.water", {"n": Loc.signed(roundi(now.water - before.water))}), now.water > before.water)
	for group: String in now.rep:
		var d: float = now.rep[group] - before.rep[group]
		if absf(d) > 0.01:
			_add(list, PICTURES[group], Loc.t("ozgarish.rep", {"kim": Loc.t("guruh." + group), "belgi": "+" if d > 0 else "−"}), d > 0)
	for i in 3:
		var d := roundi(now.outlaw[i] - before.outlaw[i])
		if d != 0:
			_add(list, ["qoriqchi", "xavf", "tamga"][i], Loc.t("ozgarish." + ["sadoqat", "dahshat", "quvgin"][i], {"n": Loc.signed(d)}), (d > 0) != (i == 2))
	if now.day != before.day:
		_add(list, "kun", Loc.t("ozgarish.day", {"n": now.day - before.day}), false)
	if now.xp > before.xp and now.money == before.money:
		_add(list, "oshdi", Loc.t("ozgarish.xp", {"n": now.xp - before.xp}), true)
	if now.clues > before.clues:
		_add(list, "xarita", Loc.t("ozgarish.clue"), true)
	elif now.places > before.places:
		_add(list, "xarita", Loc.t("ozgarish.place"), true)
	if now.debt != before.debt:
		_add(list, "xabar", Loc.t("ozgarish.debt", {"n": Loc.number(now.debt)}), now.debt < before.debt)
	if now.freight > before.freight:
		_add(list, "buyurtma", Loc.t("ozgarish.freight"), false)
	return list


static func _add(list: Array, picture: String, text: String, good: bool) -> void:
	list.append({"picture": picture, "text": text, "good": good})
