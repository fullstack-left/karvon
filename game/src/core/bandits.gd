class_name Bandits
extends RefCounted
## A meeting on the road, in three steps: dust on the horizon (WARNING), the
## talk (BANDITS), the result. A lost fight hurts but never ends the game.


static func meet(k: Karvon, size: int, boss := "") -> void:
	var b: Dictionary = k.world.bandits
	size += int(k.cargo_value() / b.extra_per_value) if boss == "" else 0
	size += int(k.world.rep.gang_more) if k.rank("qaroqchi") <= -2 else 0
	k.gang = {"size": size, "boss": boss, "brace": false, "half": false, "talked": false, "fled": false}
	k.state = Karvon.State.WARNING
	k.log.attacks += 1


# --- dust on the horizon ----------------------------------------------------

## Closes the ranks: better odds if it comes to a fight.
static func brace(k: Karvon) -> void:
	k.gang.brace = true
	k.state = Karvon.State.BANDITS


static func dodge_chance(k: Karvon) -> float:
	return k.world.bandits.dodge + k.world.skills.iztoparlik.dodge * k.skills.iztoparlik \
			+ (0.2 if k.flags.get("oytoldi") else 0.0) + Beasts.escape(k)


## Tries to go round them, which takes half a day. Caught, the caravan has had
## no time to close its ranks.
static func dodge(k: Karvon) -> bool:
	Road.delay(k, k.world.bandits.dodge_days * k.world.map.speed)
	if k.rng.randf() < dodge_chance(k):
		return _over(k, "qochdi")
	k.state = Karvon.State.BANDITS
	return false


# --- face to face -----------------------------------------------------------

## They ask less from a caravan that looks ready to fight.
static func ransom(k: Karvon) -> int:
	var b: Dictionary = k.world.bandits
	var share: float = b.ransom - b.ransom_less * win_chance(k) - k.world.skills.muzokara.ransom * k.skills.muzokara
	return maxi(int(k.world.bandits.ransom_min), roundi(k.cargo_value() * share * (0.5 if k.gang.half else 1.0)))


## Bandits who respect the caravan may take half.
static func talk(k: Karvon) -> bool:
	if k.rank("qaroqchi") < 1 or k.gang.talked:
		return false
	k.gang.talked = true
	k.gang.half = k.rank("qaroqchi") >= 2 or k.rng.randf() < 0.5
	return k.gang.half


static func pay(k: Karvon) -> void:
	Effects.pay(k, ransom(k))
	_over(k, "kelishdi")


## What has to be thrown off to run: the cheapest weight first, until the
## camels are half empty. {good: units}
static func ballast(k: Karvon) -> Dictionary:
	var goods: Array = k.world.goods.keys()
	goods.sort_custom(func(a: String, b: String) -> bool:
		var g: Dictionary = k.world.goods
		return g[a].price / g[a].weight < g[b].price / g[b].weight)
	var most: float = k.world.bandits.flee_load * k.capacity()
	var weight := float(k.load_weight())
	var least := weight * 0.8 # already light: a fifth goes anyway
	var drop := {}
	for good: String in goods:
		while drop.get(good, 0) < k.cargo[good] and (weight > most or weight > least):
			drop[good] = drop.get(good, 0) + 1
			weight -= k.world.goods[good].weight
	return drop


## A small caravan can run, a big one hardly.
static func flee_chance(k: Karvon) -> float:
	return clampf(k.world.bandits.flee - k.world.bandits.flee_camel * k.camels + Beasts.escape(k), 0.1, 0.9)


## Throws the ballast off and runs. Caught, there is no second try.
static func flee(k: Karvon) -> bool:
	if k.gang.fled:
		return false
	var drop := ballast(k)
	for good: String in drop:
		Effects.drop(k, good, drop[good])
	if k.rng.randf() < flee_chance(k):
		return _over(k, "qochdi")
	k.gang.fled = true
	return false


## The number the player sees is the number that is rolled. Every fight lost
## in a row makes the men angrier, so bad luck cannot pile up for ever.
static func win_chance(k: Karvon) -> float:
	var b: Dictionary = k.world.bandits
	var ours := pow((k.guards + 0.3) * Estate.power(k), b.power)
	var chance := ours / (ours + pow(k.gang.size, b.power))
	return clampf(chance + k.flags.get("bahrom_kuch", 0.0) + spirit(k), 0.02, b.max_chance)


## What the men have in their hearts: closed ranks, a good word, an old grudge.
static func spirit(k: Karvon) -> float:
	var b: Dictionary = k.world.bandits
	var out: float = k.bonus.get("fight", 0.0) + b.grudge * k.grudge
	out += b.brace if k.gang.get("brace", false) else 0.0
	out -= b.brace if k.gang.get("fled", false) else 0.0
	return out


## Returns true if the guards won.
static func fight(k: Karvon) -> bool:
	var b: Dictionary = k.world.bandits
	var won := k.rng.randf() < win_chance(k)
	k.bonus.erase("fight")
	if won:
		k.grudge = 0
		k.money += int(k.gang.size * b.loot)
		k.log.gifts += int(k.gang.size * b.loot)
		if k.guards > 0 and k.rng.randf() < b.hurt:
			k.guards -= 1
	else:
		k.grudge += 1
		Effects.lose_cargo(k, b.plunder)
		k.guards -= ceili(k.guards * b.guards_lost)
		if k.rng.randf() < b.camel_lost and Beasts.lose_one(k) == "" and k.camels > 2:
			k.camels -= 1
	_over(k, "yengildi" if won else "yutdi")
	return won


## What a battle led by the player has cost and brought, see Fight.battle. The
## load that is gone is the load he saw carried away; of the men who fell some
## stay behind to heal.
static func battle_over(k: Karvon, out: Dictionary) -> void:
	var b: Dictionary = k.world.bandits
	k.bonus.erase("fight")
	hurt_men(k, out.fallen)
	if out.lost > 0.0:
		Effects.lose_cargo(k, out.lost)
	if out.won:
		k.grudge = 0
		var loot := int(out.beaten * b.loot * (1.0 + 0.5 * k.title))
		k.money += loot
		k.log.gifts += loot
	else:
		k.grudge += 1
		if k.rng.randf() < b.camel_lost and Beasts.lose_one(k) == "" and k.camels > 2:
			k.camels -= 1
	_over(k, "yengildi" if out.won else "yutdi")


static func hurt_men(k: Karvon, fallen: int) -> void:
	k.guards = maxi(0, k.guards - roundi(fallen * float(k.world.bandits.stay_behind)))


## The chance to win against so many in a scene, with the ranks closed.
static func duel_chance(k: Karvon, size: int) -> float:
	var before := k.gang
	k.gang = {"size": size, "brace": true, "fled": false}
	var chance := win_chance(k)
	k.gang = before
	return chance


## A fight that belongs to a quest. What it costs is written in the quest.
static func duel(k: Karvon, size: int) -> bool:
	var won := k.rng.randf() < duel_chance(k, size)
	k.grudge = 0 if won else k.grudge + 1
	return won


## Peace for a few days: the land has seen this caravan. A chief is met only
## once on the road, however that ended.
static func _over(k: Karvon, how: String) -> bool:
	if how == "yutdi":
		Board.beaten(k)
	Story.boss_met(k, k.gang.boss, how)
	k.calm_until = k.day + int(k.world.risk.calm_days)
	k.gang = {}
	k.state = Karvon.State.ROAD if not k.trip.is_empty() else Karvon.State.TOWN
	return true
