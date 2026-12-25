class_name Raid
extends RefCounted
## The other side of the road: a caravan that passes may be fallen upon. What it
## carries and who guards it is seen before; what it costs is a name.
##   k.infamy  0..100, one less every day. Numbers: data/qaroqchi.json, "raid"


static func book(k: Karvon) -> Dictionary:
	return k.world.bandit.raid


## What this party has with it: {kind, goods: {good: units}, value, guards, sealed, poor}.
static func look(k: Karvon, kind: String) -> Dictionary:
	var spec: Dictionary = book(k).parties[kind]
	var goods := {}
	var choice: Array = book(k).poor_goods if spec.get("poor") else k.open_goods()
	for i in int(spec.goods):
		var good: String = choice[k.rng.randi() % choice.size()]
		goods[good] = int(goods.get(good, 0)) + k.rng.randi_range(int(spec.units[0]), int(spec.units[1])) + int(spec.per_title) * k.title
	var value := 0
	for good: String in goods:
		value += goods[good] * int(k.world.goods[good].price)
	return {
		"kind": kind, "goods": goods, "value": value, "poor": spec.get("poor", false),
		"guards": k.rng.randi_range(int(spec.guards[0]), int(spec.guards[1])) + int(spec.guards_title) * k.title,
		"sealed": k.rng.randf() < float(spec.sealed),
	}


static func may(k: Karvon, kind: String) -> bool:
	return k.state == Karvon.State.ROAD and book(k).parties.has(kind) and not quiet(k)


## Word runs ahead: for some days after a robbery nobody passes unready.
static func quiet(k: Karvon) -> bool:
	return k.day < int(k.flags.get("talon_kun", -99)) + int(book(k).quiet)


## The men alone, by the number the player is shown.
static func chance(k: Karvon, party: Dictionary) -> float:
	return 1.0 if party.guards < 1 else Bandits.duel_chance(k, party.guards)


## What a fight has brought: {good: units} that found room on the camels.
static func won(k: Karvon, party: Dictionary) -> Dictionary:
	var got := {}
	for good: String in party.goods:
		var before: int = k.cargo[good]
		Effects._load(k, good, party.goods[good])
		if k.cargo[good] > before:
			got[good] = k.cargo[good] - before
	k.grudge = 0
	k.flags.talagan = int(k.flags.get("talagan", 0)) + 1
	k.flags.talon_mol = int(k.flags.get("talon_mol", 0)) + party.value
	_known(k, party)
	return got


static func lost(k: Karvon, party: Dictionary) -> void:
	k.grudge += 1
	_known(k, party)


## People talk, whoever has won.
static func _known(k: Karvon, party: Dictionary) -> void:
	k.flags.talon_kun = k.day
	k.infamy = minf(100.0, k.infamy + (int(book(k).infamy_poor) if party.poor else int(book(k).infamy) + int(book(k).infamy_guard) * party.guards))
	k.add_rep("savdogar", -0.5)
	if party.poor:
		k.add_rep("kochmanchi", -0.5)
	if party.sealed: # it was the amir's
		k.add_rep("hokim", -1.0)
		k.add_rep("qaroqchi", 1.0)


static func pass_day(k: Karvon) -> void:
	k.infamy = maxf(0.0, k.infamy - float(book(k).fade))


# --- what a bad name costs ----------------------------------------------------

## The posts take double and the merchants order nothing of him.
static func known(k: Karvon) -> bool:
	return k.infamy >= float(book(k).toll_from)


static func toll_times(k: Karvon) -> float:
	return 2.0 if known(k) else 1.0


static func gate_shut(k: Karvon) -> bool:
	return k.infamy >= float(book(k).gate_from)


## For the name, and part of what was taken goes back to its owners.
static func fine(k: Karvon) -> int:
	return roundi(k.infamy * float(book(k).fine) + int(k.flags.get("talon_mol", 0)) * float(book(k).restitution))


static func pay_fine(k: Karvon, times := 1) -> void:
	Effects.pay(k, fine(k) * times)
	k.infamy = float(book(k).after_fine)
	k.flags.talon_mol = 0


static func sneak_chance(k: Karvon) -> float:
	return clampf(float(book(k).sneak) + float(book(k).sneak_skill) * k.skills.tungi_yurish, 0.0, 0.95)


## In by night. Caught, he pays twice.
static func sneak(k: Karvon) -> bool:
	if k.rng.randf() < sneak_chance(k):
		k.infamy -= 5.0
		return true
	pay_fine(k, 2)
	return false
