class_name Outlaw
extends RefCounted
## The other game: Suho, the eighth star, the summer of 1446. He is a Karvon
## as well (his men are the guards, his pack horses the camels), only his bread
## is different. Numbers: data/qaroqchi.json, "suho"; the story: R1 to R8.
##   k.outlaw  {loyalty, fear, hunt, den, share, stash: {good: units}, raids,
##             tips: [jobs], told (day of the tips), storm, patrol, hired: [day, n]}


static func book(k: Karvon) -> Dictionary:
	return k.world.bandit.suho


static func on(k: Karvon) -> bool:
	return not k.outlaw.is_empty()


static func begin(world: Dictionary, seed_value: int) -> Karvon:
	var k := Karvon.new(world, seed_value)
	var s: Dictionary = world.bandit.suho.start
	k.outlaw = {"loyalty": float(s.loyalty), "fear": float(s.fear), "hunt": float(s.hunt), "den": 1, "share": 1, "stash": {},
			"raids": 0, "tips": [], "told": -9, "storm": false, "patrol": 0, "hired": [0, 0]}
	k.money = int(s.gold)
	k.guards = int(s.men)
	k.camels = int(s.packs)
	k.flags.region = 2
	k.orders.clear()
	k.asks.clear()
	k.places[s.at] = true
	Road.wander(k)
	k.trip.pos = world.map.places[s.at].pos
	return k


static func home(k: Karvon) -> String:
	return book(k).start.at


# --- the den ----------------------------------------------------------------

static func den(k: Karvon) -> Dictionary:
	return book(k).dens[k.outlaw.den - 1]


static func den_price(k: Karvon) -> int:
	return int(book(k).dens[k.outlaw.den].price) if k.outlaw.den < book(k).dens.size() else 0


static func dig_in(k: Karvon) -> bool:
	var price := den_price(k)
	if price < 1 or k.money < price:
		return false
	k.money -= price
	k.outlaw.den += 1
	return true


static func men_most(k: Karvon) -> int:
	return int(den(k).men)


static func may_hire(k: Karvon) -> bool:
	return k.guards < men_most(k) and k.money >= int(book(k).man) and k.outlaw.loyalty >= int(book(k).man_loyalty) \
			and (int(k.outlaw.hired[0]) != k.day or int(k.outlaw.hired[1]) < int(book(k).man_most))


static func hire(k: Karvon) -> bool:
	if not may_hire(k):
		return false
	k.money -= int(book(k).man)
	k.guards += 1
	k.outlaw.hired = [k.day, (int(k.outlaw.hired[1]) if int(k.outlaw.hired[0]) == k.day else 0) + 1]
	return true


static func may_buy_pack(k: Karvon) -> bool:
	return k.camels < int(book(k).packs_most) and k.money >= int(book(k).pack)


static func buy_pack(k: Karvon) -> bool:
	if not may_buy_pack(k):
		return false
	k.money -= int(book(k).pack)
	k.camels += 1
	return true


# --- whom the spies have seen ------------------------------------------------

## New tips after some days, or when there are none left. They hang in the den.
static func listen(k: Karvon) -> void:
	if k.day < int(k.outlaw.told) + int(book(k).tips_last) and not k.outlaw.tips.is_empty():
		return
	k.outlaw.told = k.day
	k.outlaw.tips = []
	var kinds: Array = book(k).kinds.keys().filter(func(kind: String) -> bool:
		return k.outlaw.fear >= float(book(k).kinds[kind].fear) and not book(k).kinds[kind].get("poor", false))
	for i in int(den(k).tips):
		var poor: bool = i == 0 and k.rng.randf() < 0.3
		var tip := _tip(k, "kambagal" if poor else kinds[k.rng.randi() % kinds.size()])
		if not tip.is_empty():
			k.outlaw.tips.append(tip)


## A caravan that will rest beside the road for some days.
static func _tip(k: Karvon, kind: String) -> Dictionary:
	var at := _resting_place(k)
	if at.is_empty():
		return {}
	k.flags.taxta = int(k.flags.get("taxta", 0)) + 1
	var job := look(k, kind)
	job.merge({"id": k.flags.taxta, "kind": "talon", "party": kind, "from": home(k), "to": at[0], "road": at[0], "spots": [at[1]],
			"days": 4, "until": k.day + 4, "done": false, "pay": job.value}, true)
	return job


## What such a caravan has with it.
static func look(k: Karvon, kind: String) -> Dictionary:
	var spec: Dictionary = book(k).kinds[kind]
	var share: float = k.outlaw.fear / 100.0
	var good: String = spec.goods[k.rng.randi() % spec.goods.size()]
	var units := k.rng.randi_range(int(spec.units[0]), int(spec.units[1])) + roundi(share * float(spec.per_fear))
	var guards := k.rng.randi_range(int(spec.guards[0]), int(spec.guards[1])) + roundi(share * float(spec.per_fear_guards))
	return {"goods": {good: units}, "value": units * int(k.world.goods[good].price), "guards": guards,
			"sealed": spec.get("sealed", false), "poor": spec.get("poor", false)}


static func _resting_place(k: Karvon) -> Array:
	var map: Dictionary = k.world.map
	var from: Vector2 = map.places[home(k)].pos
	var roads: Array = map.roads.keys().filter(func(r: String) -> bool:
		return map.roads[r].ends.all(func(c: String) -> bool: return int(map.places[c].region) <= 2))
	for i in 120:
		var road: String = roads[k.rng.randi() % roads.size()]
		var line: PackedVector2Array = map.roads[road].line
		var gone := k.rng.randf_range(0.12, 0.88) * Land.length(line)
		var ahead := (Land.point(line, gone + 5.0) - Land.point(line, gone)).normalized()
		var pos := Land.point(line, gone) + ahead.orthogonal() * (16.0 if k.rng.randf() < 0.5 else -16.0)
		var far := pos.distance_to(from)
		if far < float(book(k).far[0]) or far > float(book(k).far[1]):
			continue
		var free := true
		for id: String in map.places:
			free = free and pos.distance_to(map.places[id].pos) > (300.0 if "sh" in map.places[id].type else 95.0)
		for river: String in map.rivers:
			free = free and Land.nearest(map.rivers[river], pos).far > 70.0
		for tip: Dictionary in k.outlaw.tips:
			free = free and pos.distance_to(tip.spots[0]) > 250.0
		if free:
			return [road, pos]
	return []


## The den sends its men after this one: the others are let go.
static func choose(k: Karvon, tip: Dictionary) -> void:
	k.jobs = k.jobs.filter(func(j: Dictionary) -> bool: return j.kind != "talon")
	k.outlaw.tips.erase(tip)
	k.jobs.append(tip)


# --- the ambush ---------------------------------------------------------------

## So many of them come to stand up: the rest are asleep or run.
static func awake(k: Karvon, job: Dictionary, night: bool) -> int:
	var part := 1.0 - float(book(k).surprise) - (float(book(k).night) if night else 0.0)
	return maxi(1, roundi(int(job.guards) * part)) if int(job.guards) > 0 else 0


static func chance(k: Karvon, size: int) -> float:
	return 1.0 if size < 1 else Bandits.duel_chance(k, size)


## That they leave the half and go, when they hear his name.
static func scare_chance(k: Karvon, job: Dictionary) -> float:
	var s: Array = book(k).scare
	return clampf(float(s[0]) + k.outlaw.fear / 100.0 - int(job.guards) * float(s[2]), 0.0, float(s[1]))


## Returns {good: units} that found room on the horses.
static func won(k: Karvon, job: Dictionary, part := 1.0) -> Dictionary:
	var got := {}
	for good: String in job.goods:
		var before: int = k.cargo[good]
		Effects._load(k, good, roundi(int(job.goods[good]) * part))
		if k.cargo[good] > before:
			got[good] = k.cargo[good] - before
	var w: Dictionary = book(k).poor if job.poor else book(k).win
	k.outlaw.raids += 1
	if job.poor:
		k.outlaw.poor = int(k.outlaw.get("poor", 0)) + 1
	_change(k, float(w.loyalty), float(w.get("sealed_fear", 0.0) if job.sealed else w.fear), float(w.get("sealed_hunt", 0.0) if job.sealed else w.hunt))
	k.grudge = 0
	_done(k, job)
	return got


static func lost(k: Karvon, job: Dictionary) -> void:
	var l: Dictionary = book(k).loss
	_change(k, float(l.loyalty), float(l.fear), float(l.hunt))
	_done(k, job)


static func _done(k: Karvon, job: Dictionary) -> void:
	job.done = true
	k.jobs.erase(job)


## Men who fell: some of them are on their feet again in the den.
static func hurt(k: Karvon, fallen: int) -> void:
	k.guards = maxi(1, k.guards - roundi(fallen * (1.0 - float(book(k).heal))))


static func _change(k: Karvon, loyalty: float, fear: float, hunt: float) -> void:
	k.outlaw.loyalty = clampf(k.outlaw.loyalty + loyalty, 0.0, 100.0)
	k.outlaw.fear = clampf(k.outlaw.fear + fear, 0.0, 100.0)
	k.outlaw.hunt = clampf(k.outlaw.hunt + hunt, 0.0, 100.0)


## What a quest does: {"loyalty": 5, "fear": 3, "hunt": -20, "men": 2}.
static func gain(k: Karvon, what: Dictionary) -> void:
	if on(k):
		_change(k, float(what.get("loyalty", 0.0)), float(what.get("fear", 0.0)), float(what.get("hunt", 0.0)))
		k.guards = clampi(k.guards + int(what.get("men", 0)), 1, 60)


# --- sharing ------------------------------------------------------------------

## What the buyer in the black tent gives for the whole pile.
static func pile(k: Karvon) -> int:
	return roundi(k.cargo_value() * float(book(k).market))


## `how` 0..2: what the men get, and what they think of it.
static func divide(k: Karvon, how: int) -> bool:
	var sum := pile(k)
	if sum < 1:
		return false
	var share: Array = book(k).shares[how]
	k.money += roundi(sum * (1.0 - float(share[0])))
	for good: String in k.cargo:
		k.cargo[good] = 0
		k.paid[good] = 0
	_change(k, float(share[1]), 0.0, 0.0)
	k.outlaw.share = how
	return true


# --- a day ----------------------------------------------------------------------

## Instead of Road.day_at: nobody pays wages and drinks from skins here.
static func day_at(k: Karvon, pos: Vector2, passed: Array) -> Dictionary:
	var zone := Land.zone(k.world.map, pos)
	k.trip.zone = zone.id
	k.trip.pos = pos
	k.pass_day()
	for place: String in passed:
		k.places[place] = true
	var at_home := pos.distance_to(k.world.map.places[home(k)].pos) < 200.0
	_eat(k)
	_change(k, 0.0, 0.0, -float(den(k).calm) * (1.0 if at_home else 0.4))
	if k.outlaw.hunt >= float(book(k).storm_at):
		k.outlaw.storm = true
	elif not at_home and k.rng.randf() < k.outlaw.hunt / 100.0 * float(book(k).patrol):
		var size: Array = book(k).patrol_size
		k.outlaw.patrol = roundi(lerpf(float(size[0]), float(size[1]), k.outlaw.hunt / 100.0))
	return {"zone": zone.id, "places": passed, "pace": 1.0, "slow": []}


static func _eat(k: Karvon) -> void:
	var cost := k.guards * int(book(k).food)
	if k.money >= cost:
		k.money -= cost
	else:
		k.money = 0
		_change(k, float(book(k).hungry), 0.0, 0.0)
	if k.outlaw.loyalty < float(book(k).leave_below) and k.guards > 1:
		k.guards -= 1
		k.outlaw.left = int(k.outlaw.get("left", 0)) + 1


## The amir's horsemen before the den.
static func storm_size(k: Karvon) -> int:
	var s: Array = book(k).storm_size
	return int(s[0]) + int(s[1]) * int(k.outlaw.den)


static func stormed(k: Karvon, held: bool) -> void:
	k.outlaw.storm = false
	k.outlaw.hunt = float(book(k).storm_after)
	if held:
		_change(k, 8.0, 10.0, 0.0)
		return
	k.money = roundi(k.money * (1.0 - float(book(k).storm_lost)))
	for good: String in k.cargo:
		Effects.drop(k, good, ceili(k.cargo[good] * float(book(k).storm_lost)))
	_change(k, -10.0, -10.0, 0.0)
