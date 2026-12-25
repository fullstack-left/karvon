class_name Effects
extends RefCounted
## What a choice changes. Events and quests describe it in JSON, for example
##   {"money": [50, 110], "delay": 300, "rep": {"savdogar": 0.5}}
## and this one function carries it out. [a, b] is a random number in between.


static func apply(k: Karvon, fx: Dictionary) -> void:
	for what: String in fx:
		var v: Variant = fx[what]
		match what:
			"money":
				var sum := _number(k, v)
				if sum >= 0:
					k.money += sum
					k.log.gifts += sum
				else:
					pay(k, -sum)
			"guard_pay":
				pay(k, k.guards * int(v))
			"tax":
				Deals.pay_toll(k, k.trip.get("road", ""), v)
			"goods":
				for good: String in v:
					_load(k, _good(k, good), _number(k, v[good]))
			"offer":
				k.event.offer = {"good": _good(k, v.good), "units": _number(k, v.units), "cut": v.cut}
			"lose":
				lose_cargo(k, v)
			"camels":
				k.camels = clampi(k.camels + int(v), 2, k.camels_max())
			"guards":
				k.guards = maxi(0, k.guards + int(v))
			"skins":
				k.skins = mini(k.skins + int(v), int(k.world.water.skins_max))
			"water":
				k.water = k.water_room() if v is String else clampf(k.water + v, 0.0, k.water_room())
			"days":
				for i in int(v):
					Road.wait_day(k)
			"delay":
				Road.delay(k, v)
			"rep":
				for group: String in v:
					k.add_rep(group, v[group])
			"xp":
				k.xp += int(v)
			"fight", "sell":
				k.bonus[what] = v
			"calm":
				k.calm_until = maxi(k.calm_until, k.day + int(v))
			"hear":
				News.hear(k, int(v))
			"place":
				for id: String in v if v is Array else [v]:
					k.places[id] = true
			"clue":
				if not v in k.clues:
					k.clues.append(v)
			"flag":
				k.flags.merge(v, true)
			"pay_debt":
				k.money -= int(k.flags.get("qarz", 0))
				k.flags.qarz = 0
			"clear_cargo": # the goods of a delivery, handed over
				for good: String in v:
					drop(k, good, int(v[good]))
			"for_days": # a flag that wears off: {"xafa": 10}
				for flag: String in v:
					k.flags[flag] = k.day + int(v[flag])
			"fort": # {"people": 1, "food": 10, "purse": 100, "toll": 1.2, "soqchi": 1}
				Fort.gain(k, v)
			"outlaw":
				Outlaw.gain(k, v)
			"gang":
				Bandits.meet(k, int(v))
			_:
				push_error("noma'lum ta'sir: " + what)


## Takes money; what the purse lacks is taken in goods, dearest first.
static func pay(k: Karvon, sum: int) -> void:
	var left := sum - k.money
	k.money = maxi(0, k.money - sum)
	var goods: Array = k.world.goods.keys()
	goods.reverse()
	for good: String in goods:
		while left > 0 and k.cargo[good] > 0:
			drop(k, good, 1)
			left -= int(k.world.goods[good].price)


## A share of every good on board is gone. Rounded up: a loss is always felt.
static func lose_cargo(k: Karvon, share: float) -> void:
	for good: String in k.cargo:
		drop(k, good, ceili(k.cargo[good] * share - 0.001))
	if not k.freight.is_empty():
		k.freight.lost = 1.0 - (1.0 - k.freight.lost) * (1.0 - share)


static func drop(k: Karvon, good: String, count: int) -> void:
	var n := mini(count, k.cargo[good])
	if n > 0:
		k.paid[good] -= roundi(float(k.paid[good]) * n / k.cargo[good])
		k.cargo[good] -= n


## Is a choice open to the player? {"money": 20, "flag": "bahrom", "done": ["1.5"]}
static func fits(k: Karvon, need: Dictionary) -> bool:
	for what: String in need:
		var v: Variant = need[what]
		var good := true
		match what:
			"money":
				good = k.money >= int(v)
			"guards":
				good = k.guards >= int(v)
			"water":
				good = k.water >= v
			"skins_below":
				good = k.skins < int(v)
			"no_receipt":
				good = Deals.toll(k, k.trip.get("road", "")) > 0
			"flag":
				good = bool(k.flags.get(v, false))
			"flag_is":
				for flag: String in v:
					good = good and str(k.flags.get(flag, "")) == str(v[flag])
			"no_flag":
				good = not k.flags.get(v, false)
			"debt":
				good = k.money >= int(k.flags.get("qarz", 0))
			"rep":
				for group: String in v:
					good = good and k.rank(group) >= int(v[group])
			"clues":
				good = k.clues.size() >= int(v)
			"entered":
				for zone: String in v:
					good = good and k.flags.get("kirdi_" + zone, 0) >= int(v[zone])
			"started":
				good = v.all(func(id: String) -> bool: return k.quests.has(id))
			"inn":
				good = Estate.inn_level(k, v) > 0
			"shop":
				good = Estate.shop_level(k, v) > 0
			"shops":
				good = k.shops.size() >= int(v)
			"title":
				good = k.title >= int(v)
			"cargo":
				for item: String in v:
					good = good and k.cargo[item] >= int(v[item])
			"fort": # so many steps, 0: none yet
				good = int(k.fort.get("step", 0)) >= int(v) if int(v) > 0 else k.fort.is_empty()
			"outlaw": # {"raids": 2, "fear": 20, "den": 2, "poor": 1}
				for what_of_him: String in v:
					good = good and float(k.outlaw.get(what_of_him, 0.0)) >= float(v[what_of_him])
			"people":
				good = int(k.fort.get("people", 0)) >= int(v)
			"done":
				good = v.all(func(id: String) -> bool: return Story.is_done(k, id))
			_:
				push_error("noma'lum shart: " + what)
		if not good:
			return false
	return true


# --- inside -----------------------------------------------------------------

static func _load(k: Karvon, good: String, count: int) -> void:
	while count > 0 and k.has_room(good):
		k.cargo[good] += 1
		k.log.gifts += int(k.world.goods[good].price)
		count -= 1


static func _good(k: Karvon, good: String) -> String:
	return k.open_goods()[k.rng.randi() % k.open_goods().size()] if good == "tasodifiy" else good


static func _number(k: Karvon, v: Variant) -> int:
	return k.rng.randi_range(int(v[0]), int(v[1])) if v is Array else int(v)
