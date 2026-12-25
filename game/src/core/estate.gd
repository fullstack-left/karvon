class_name Estate
extends RefCounted
## What money turns into: standing among merchants, workshops, inns of one's
## own and better arms. Numbers and names: data/mulk.json, the thoughts behind
## them: docs/RIVOJ.md.
##   k.title   0..4
##   k.shops   city -> {level, stock, raw}       stock is what waits for the caravan
##   k.inns    city -> {level, purse, store, paid}
##   k.arms    kind -> 0..3


static func book(k: Karvon) -> Dictionary:
	return k.world.mulk


# --- standing ---------------------------------------------------------------

static func title_name(k: Karvon) -> String:
	return book(k).titles[k.title].name


## What the next title asks for: [{what, have, need}], [] at the top.
static func wants(k: Karvon) -> Array:
	if k.title >= book(k).titles.size() - 1:
		return []
	var next: Dictionary = book(k).titles[k.title + 1]
	var list := [{"what": "boylik", "have": Ledger.worth(k), "need": int(next.worth)}]
	var need: Dictionary = next.get("need", {})
	if need.get("debt") and k.flags.has("qarz"):
		list.append({"what": "qarz", "have": 0 if int(k.flags.qarz) > 0 else 1, "need": 1})
	if need.has("shops"):
		list.append({"what": "ustaxona", "have": k.shops.size(), "need": int(need.shops)})
	if need.has("inns"):
		list.append({"what": "saroylar", "have": inns(k), "need": int(need.inns)})
	return list


## One step up if everything asked for is there.
static func rise(k: Karvon) -> bool:
	var list := wants(k)
	if list.is_empty() or list.any(func(w: Dictionary) -> bool: return w.have < w.need):
		return false
	k.title += 1
	return true


static func guards_max(k: Karvon) -> int:
	return int(book(k).titles[k.title].guards)


## Camels the title allows on top of the stable at home.
static func more_camels(k: Karvon) -> int:
	var sum := 0
	for i in k.title + 1:
		sum += int(book(k).titles[i].camels)
	return sum


# --- workshops --------------------------------------------------------------

static func shop_level(k: Karvon, city: String) -> int:
	return k.shops.get(city, {}).get("level", 0)


## The price of the next level, 0 if there is none.
static func shop_price(k: Karvon, city: String) -> int:
	var spec: Dictionary = book(k).shops.get(city, {})
	var level := shop_level(k, city)
	return int(spec.price[level]) if not spec.is_empty() and level < spec.price.size() else 0


static func may_build_shop(k: Karvon) -> bool:
	var price := shop_price(k, k.city)
	return price > 0 and k.title >= int(book(k).shop_title) and k.money >= price and k.state == Karvon.State.TOWN


static func build_shop(k: Karvon) -> bool:
	if not may_build_shop(k):
		return false
	k.money -= shop_price(k, k.city)
	if not k.shops.has(k.city):
		k.shops[k.city] = {"level": 0, "stock": 0.0, "raw": 0}
	k.shops[k.city].level += 1
	return true


static func per_day(k: Karvon, city: String) -> float:
	var level := shop_level(k, city)
	return float(book(k).shops[city].day[level - 1]) if level > 0 else 0.0


## So much waits at most: then the masters rest.
static func shop_room(k: Karvon, city: String) -> int:
	return roundi(per_day(k, city) * book(k).shop_days * (2.0 if inn_level(k, city) >= 2 else 1.0))


## Finished goods go on board for what they cost to make. Returns units.
static func fetch(k: Karvon, count: int) -> int:
	var shop: Dictionary = k.shops.get(k.city, {})
	if shop.is_empty() or k.state != Karvon.State.TOWN:
		return 0
	var spec: Dictionary = book(k).shops[k.city]
	var room := int((k.capacity() - k.load_weight()) / k.world.goods[spec.gives].weight)
	var n := mini(mini(count, int(shop.stock)), mini(room, int(k.money / spec.coin)))
	if n < 1:
		return 0
	shop.stock -= n
	k.money -= n * int(spec.coin)
	k.cargo[spec.gives] += n
	k.paid[spec.gives] += n * int(spec.coin)
	return n


## Leaves what the masters work with. Returns units.
static func supply(k: Karvon, count: int) -> int:
	var spec: Dictionary = book(k).shops.get(k.city, {})
	if not k.shops.has(k.city) or not spec.has("raw") or k.state != Karvon.State.TOWN:
		return 0
	var shop: Dictionary = k.shops[k.city]
	var n := mini(mini(count, k.cargo[spec.raw]), int(book(k).raw_most) * int(shop.level) - int(shop.raw))
	if n < 1:
		return 0
	k.paid[spec.raw] -= Market.cost_of(k, spec.raw, n)
	k.cargo[spec.raw] -= n
	shop.raw += n
	_forget_today(k, spec.raw)
	return n


## What the seal of the seven stars adds to a good one's own masters make (H3).
static func seal(k: Karvon, good: String) -> float:
	if not k.flags.get("muhr"):
		return 0.0
	for city: String in k.shops:
		if book(k).shops[city].gives == good:
			return float(book(k).seal[1 if k.flags.get("yodgor") else 0])
	return 0.0


# --- inns -------------------------------------------------------------------

## The father's house counts from the day it is home again.
static func inn_level(k: Karvon, city: String) -> int:
	return maxi(k.inns.get(city, {}).get("level", 0), 1 if city == book(k).inns.home and k.flags.get("saroy") else 0)


static func inns(k: Karvon) -> int:
	var n := 0
	for city: String in k.world.cities:
		n += 1 if inn_level(k, city) > 0 else 0
	return n


## At home the first step is the father's own, see quest 2.9.
static func inn_price(k: Karvon, city: String) -> int:
	var level := inn_level(k, city)
	if level >= book(k).inns.price.size() or (city == book(k).inns.home and level == 0):
		return 0
	return int(book(k).inns.price[level])


static func may_build_inn(k: Karvon) -> bool:
	var price := inn_price(k, k.city)
	return price > 0 and k.title >= int(book(k).inn_title) and k.money >= price and k.state == Karvon.State.TOWN


static func build_inn(k: Karvon) -> bool:
	if not may_build_inn(k):
		return false
	k.money -= inn_price(k, k.city)
	var level := inn_level(k, k.city) + 1
	_inn(k, k.city).level = level
	return true


static func _inn(k: Karvon, city: String) -> Dictionary:
	if not k.inns.has(city):
		k.inns[city] = {"level": 0, "purse": 0, "store": {}, "paid": {}}
	return k.inns[city]


## What the guests have paid since the last visit.
static func take_purse(k: Karvon) -> int:
	var sum := int(k.inns.get(k.city, {}).get("purse", 0))
	if sum > 0:
		k.inns[k.city].purse = 0
		k.money += sum
	return sum


static func store_room(k: Karvon, city: String) -> int:
	var level := inn_level(k, city)
	return int(book(k).inns.store[level - 1]) if level > 0 else 0


static func stored(k: Karvon, city: String, good: String) -> int:
	return int(k.inns.get(city, {}).get("store", {}).get(good, 0))


static func stored_weight(k: Karvon, city: String) -> int:
	var sum := 0
	for good: String in k.inns.get(city, {}).get("store", {}):
		sum += stored(k, city, good) * int(k.world.goods[good].weight)
	return sum


## From the camels into the store: what was bought here today may go in too, and
## then it can be sold here on another day.
static func put_in(k: Karvon, good: String, count: int) -> int:
	var room := int((store_room(k, k.city) - stored_weight(k, k.city)) / k.world.goods[good].weight)
	var n := mini(mini(count, k.cargo[good]), room)
	if n < 1 or k.state != Karvon.State.TOWN:
		return 0
	var cost := Market.cost_of(k, good, n)
	var inn := _inn(k, k.city)
	k.cargo[good] -= n
	k.paid[good] -= cost
	inn.store[good] = stored(k, k.city, good) + n
	inn.paid[good] = int(inn.paid.get(good, 0)) + cost
	_forget_today(k, good)
	return n


static func take_out(k: Karvon, good: String, count: int) -> int:
	var room := int((k.capacity() - k.load_weight()) / k.world.goods[good].weight)
	var n := mini(mini(count, stored(k, k.city, good)), room)
	if n < 1 or k.state != Karvon.State.TOWN:
		return 0
	var inn: Dictionary = k.inns[k.city]
	var cost := roundi(float(inn.paid[good]) * n / inn.store[good])
	inn.store[good] -= n
	inn.paid[good] -= cost
	k.cargo[good] += n
	k.paid[good] += cost
	if inn.store[good] == 0:
		inn.store.erase(good)
		inn.paid.erase(good)
	return n


## Goods bought today that left the camels cannot be given back any more.
static func _forget_today(k: Karvon, good: String) -> void:
	var t: Dictionary = k.today.get(good, {})
	var over: int = int(t.get("units", 0)) + int(t.get("credit", 0)) - k.cargo[good]
	for part: String in ["units", "credit"]:
		var n := clampi(over, 0, int(t.get(part, 0)))
		if n > 0:
			if part == "units":
				t.cost -= roundi(float(t.cost) * n / t.units)
			t[part] -= n
			over -= n


# --- arms -------------------------------------------------------------------

static func arms_price(k: Karvon, kind: String) -> int:
	var level := int(k.arms.get(kind, 0))
	return int(book(k).arms[kind].price[level]) if level < book(k).arms[kind].price.size() else 0


## Better smiths work for better known merchants.
static func may_arm(k: Karvon, kind: String) -> bool:
	var price := arms_price(k, kind)
	return price > 0 and k.title >= int(book(k).arms_title[k.arms.get(kind, 0)]) and k.money >= price and k.state == Karvon.State.TOWN


static func arm(k: Karvon, kind: String) -> bool:
	if not may_arm(k, kind):
		return false
	k.money -= arms_price(k, kind)
	k.arms[kind] = int(k.arms.get(kind, 0)) + 1
	return true


## How much more a man is worth in a fight with these arms: 1.0 with none.
static func power(k: Karvon) -> float:
	var sum := 1.0
	for kind: String in k.arms:
		sum += int(k.arms[kind]) * float(book(k).arms[kind].power)
	return sum


# --- time and worth ---------------------------------------------------------

static func pass_day(k: Karvon) -> void:
	for city: String in k.shops:
		var shop: Dictionary = k.shops[city]
		var made := minf(per_day(k, city), maxf(0.0, shop_room(k, city) - shop.stock))
		if book(k).shops[city].has("raw"):
			made = minf(made, shop.raw)
			shop.raw -= made
		shop.stock += made
	for city: String in k.world.cities:
		var level := inn_level(k, city)
		if level > 0:
			var each := int(book(k).inns.guests[level - 1])
			var inn := _inn(k, city)
			inn.purse = mini(inn.purse + each, each * int(book(k).inns.guest_days))


## All the money that has gone into it.
static func worth(k: Karvon) -> int:
	var sum := 0
	for city: String in k.shops:
		for i in int(k.shops[city].level):
			sum += int(book(k).shops[city].price[i])
	for city: String in k.inns:
		for i in range(1 if city == book(k).inns.home else 0, int(k.inns[city].level)):
			sum += int(book(k).inns.price[i])
		for good: String in k.inns[city].paid:
			sum += int(k.inns[city].paid[good])
	for kind: String in k.arms:
		for i in int(k.arms[kind]):
			sum += int(book(k).arms[kind].price[i])
	return sum
