class_name Market
extends RefCounted
## Prices and orders. A price is
##   what the town usually asks × news × how full the market is,
## and the last two always have a reason the player can read: reasons().


const MEMORY := 21 # days of prices a bazaar remembers


# --- prices -----------------------------------------------------------------

## What everybody expects in that town, without news and without a glut.
static func usual(w: Dictionary, city: String, good: String) -> float:
	return w.goods[good].price * w.cities[city][good]


static func price(k: Karvon, city: String, good: String) -> float:
	return usual(k.world, city, good) * News.factor(k, city, good) * glut(k.world, k.shift[city][good])


## What one more unit costs here now.
static func buy_price(k: Karvon, good: String) -> int:
	return _buy_unit(k, good, k.shift[k.city][good])


## What the next unit sold here brings: a little less than it costs to buy,
## more while the town has an order open for it.
static func sell_price(k: Karvon, good: String) -> int:
	return _sell_unit(k, good, k.shift[k.city][good], wanted(k, k.city, good) > 0)


## The honest guess for another town: usual price, the news the player has
## heard and the player's own glut wearing off till that day.
static func estimate(k: Karvon, city: String, good: String, on_day: int) -> float:
	var calm := pow(1.0 - k.world.market.settle_per_day, maxi(0, on_day - k.day))
	return usual(k.world, city, good) * News.factor(k, city, good, on_day) * glut(k.world, k.shift[city][good] * calm)


## Units the town's order still asks for. Orders are what makes the short,
## dangerous road worth taking: without a deadline the safe one always won.
static func wanted(k: Karvon, city: String, good: String, on_day := -1) -> int:
	var o: Dictionary = k.orders.get(city, {})
	return int(o.units) if o.get("good") == good and maxi(k.day, on_day) <= o.until else 0


## A town that pays extra for something has none of it to sell.
static func in_stock(k: Karvon, good: String) -> bool:
	return wanted(k, k.city, good) == 0


## Why the price is not the usual one: [{what: "xabar"/"toldi"/"buyurtma", ...}].
static func reasons(k: Karvon, city: String, good: String) -> Array:
	var list := []
	for n: Dictionary in k.news:
		if n.get("city") == city and n.known and k.world.news_list[n.id].goods.has(good):
			list.append({"what": "xabar", "text": News.text(k, n), "until": n.until})
	if absf(k.shift[city][good]) > 0.08:
		list.append({"what": "toldi" if k.shift[city][good] < 0.0 else "kamaydi"})
	if Estate.seal(k, good) > 0.0:
		list.append({"what": "muhr", "p": roundi(Estate.seal(k, good) * 100.0)})
	if wanted(k, city, good) > 0:
		list.append({"what": "buyurtma", "units": wanted(k, city, good), "until": k.orders[city].until})
	return list


# --- trading ----------------------------------------------------------------

## How far the price is from the usual one: 0.12 is 12% dearer.
static func trend(k: Karvon, city: String, good: String) -> float:
	return price(k, city, good) / usual(k.world, city, good) - 1.0


## What `count` units would cost ("ol") or bring ("sot") here, and the profit
## on what they cost. The market screen shows this before the player agrees.
static func quote(k: Karvon, side: String, good: String, count: int) -> Dictionary:
	var shift: float = k.shift[k.city][good]
	var depth: float = k.world.goods[good].depth
	var order := wanted(k, k.city, good)
	var total := 0
	for i in count:
		if side == "ol":
			total += _buy_unit(k, good, shift)
			shift += depth
		else:
			total += _sell_unit(k, good, shift, order > 0)
			order -= 1
			if order < 0:
				shift -= depth
	return {"total": total, "profit": total - cost_of(k, good, count) if side == "sot" else 0}


## Units one could pay for and load now.
static func affordable(k: Karvon, good: String) -> int:
	if not in_stock(k, good) or k.state != Karvon.State.TOWN:
		return 0
	var room := int((k.capacity() - k.load_weight()) / k.world.goods[good].weight)
	var shift: float = k.shift[k.city][good]
	var left := k.money
	var n := 0
	while n < room:
		left -= _buy_unit(k, good, shift)
		if left < 0:
			break
		shift += k.world.goods[good].depth
		n += 1
	return n


## Buys up to `count`, as far as the money and the camels allow. Returns units bought.
static func buy(k: Karvon, good: String, count: int) -> int:
	var done := 0
	while done < count and may_buy(k, good) and k.money >= buy_price(k, good):
		var cost := buy_price(k, good)
		k.money -= cost
		take(k, good, cost)
		k.today[good].units += 1
		k.today[good].cost += cost
		done += 1
	return done


static func may_buy(k: Karvon, good: String) -> bool:
	return k.state == Karvon.State.TOWN and in_stock(k, good) and k.has_room(good)


## Puts one unit on board that cost `cost`, and moves the price.
static func take(k: Karvon, good: String, cost: int) -> void:
	k.cargo[good] += 1
	k.paid[good] += cost
	k.shift[k.city][good] += k.world.goods[good].depth
	if not k.today.has(good):
		k.today[good] = {"units": 0, "cost": 0, "credit": 0}


## Changed your mind? What was bought today goes back for what it cost.
static func give_back(k: Karvon, good: String, count: int) -> int:
	var t: Dictionary = k.today.get(good, {})
	var n := mini(count, t.get("units", 0))
	if n < 1 or k.state != Karvon.State.TOWN:
		return 0
	var cost := roundi(float(t.cost) * n / t.units)
	k.money += cost
	k.cargo[good] -= n
	k.paid[good] = maxi(0, k.paid[good] - cost)
	k.shift[k.city][good] -= k.world.goods[good].depth * n
	t.units -= n
	t.cost -= cost
	return n


## Units that may be sold here. What was bought in this town today may not:
## otherwise a good handshake would be free money.
static func sellable(k: Karvon, good: String) -> int:
	var t: Dictionary = k.today.get(good, {})
	return k.cargo[good] - t.get("units", 0) - t.get("credit", 0)


## Sells up to `count`. Each unit pushes the price down. Returns units sold.
static func sell(k: Karvon, good: String, count: int) -> int:
	var n := mini(count, sellable(k, good))
	if n < 1 or k.state != Karvon.State.TOWN:
		return 0
	var cost := cost_of(k, good, n)
	var income := 0
	for i in n:
		income += sell_price(k, good)
		if wanted(k, k.city, good) > 0:
			k.orders[k.city].units -= 1
			if k.orders[k.city].units == 0:
				Deals.order_done(k, k.city)
		else:
			k.shift[k.city][good] -= k.world.goods[good].depth
	k.cargo[good] -= n
	k.paid[good] -= cost
	k.money += income
	k.xp += maxi(0, income - cost)
	k.flags.sotdi = true
	Story.sold(k, good, n)
	return n


# --- time -------------------------------------------------------------------

## The caravan enters a town: a new stay, and the gossip of the caravanserai.
static func arrive(k: Karvon) -> void:
	k.today = {}
	k.haggle = {}
	k.flags.erase("sotdi")
	k.water = k.water_room()
	k.places[k.city] = true
	News.arrive(k)
	Deals.settle(k)
	Deals.deliver(k)
	Deals.post_loads(k)


## The days before the story: a bazaar was alive before anybody came to it.
## With `lasting` its last mood is also the mood of the first day.
static func recall(k: Karvon, lasting: bool) -> void:
	var m: Dictionary = k.world.market
	var past := RandomNumberGenerator.new() # its own dice, the game's stay as they were
	past.seed = k.rng.seed + 1449
	for c: String in k.shift:
		k.history[c] = {}
		for good: String in k.shift[c]:
			var mood := past.randfn(0.0, 0.10)
			var days := []
			for i in MEMORY:
				mood = mood * (1.0 - m.settle_per_day) + past.randfn(0.0, m.noise * 1.5)
				if past.randf() < 0.06: # some caravan came, or did not
					mood += past.randf_range(-0.22, 0.22)
				days.append(roundi(usual(k.world, c, good) * glut(k.world, mood)))
			k.history[c][good] = days
			if lasting:
				k.shift[c][good] = clampf(mood, -0.16, 0.16)


static func _remember(k: Karvon) -> void:
	for c: String in k.history:
		for good: String in k.history[c]:
			var days: Array = k.history[c][good]
			days.append(roundi(price(k, c, good)))
			if days.size() > MEMORY:
				days.pop_front()


static func pass_day(k: Karvon) -> void:
	_remember(k)
	var m: Dictionary = k.world.market
	for c: String in k.shift:
		for good: String in k.shift[c]:
			k.shift[c][good] = k.shift[c][good] * (1.0 - m.settle_per_day) + k.rng.randfn(0.0, m.noise)
	for c: String in k.open_cities():
		if k.orders.has(c) and (k.day > k.orders[c].until or k.orders[c].units <= 0):
			Deals.order_over(k, c)
		if not k.orders.has(c) and k.rng.randf() < 1.0 / k.world.orders.every_days and not Raid.known(k):
			_post_order(k, c)
	for v: String in k.world.villages:
		if k.asks.has(v) and (k.day > k.asks[v].until or k.asks[v].units <= 0):
			k.asks.erase(v)
		if not k.asks.has(v) and k.world.map.places[v].region <= k.flags.region \
				and k.rng.randf() < 1.0 / k.world.asks.every_days:
			_post_ask(k, v)


static func _post_order(k: Karvon, c: String) -> void:
	var goods: Array = k.open_goods().filter(
			func(good: String) -> bool: return k.world.cities[c][good] >= 1.0)
	var good: String = goods[k.rng.randi() % goods.size()]
	var size: Array = k.world.goods[good].order
	var lasts: Array = k.world.orders.lasts
	k.orders[c] = {
		"good": good, "units": k.rng.randi_range(int(size[0]), int(size[1])), "promised": false,
		"until": k.day + k.rng.randi_range(int(lasts[0]), int(lasts[1])),
	}


## A village by the long road wants a little of something and pays well for
## it: that is what the safe roads are good for.
static func _post_ask(k: Karvon, v: String) -> void:
	var a: Dictionary = k.world.asks
	var good: String = k.world.villages[v][k.rng.randi() % k.world.villages[v].size()]
	var g: Dictionary = k.world.goods[good]
	k.asks[v] = {
		"good": good, "price": roundi(g.price * a.price),
		"units": maxi(2, roundi(k.rng.randf_range(a.units[0], a.units[1]) / g.depth)),
		"until": k.day + k.rng.randi_range(int(a.lasts[0]), int(a.lasts[1])),
	}


# --- inside -----------------------------------------------------------------

## Never under 20% and never over 180%, however much is traded.
static func glut(w: Dictionary, shift: float) -> float:
	return 1.0 + w.market.swing * tanh(shift / w.market.swing)


static func _buy_unit(k: Karvon, good: String, shift: float) -> int:
	var dear: float = 1.0 + (k.world.rep.dear if k.rank("savdogar") <= -2 else 0.0)
	return maxi(1, roundi(usual(k.world, k.city, good) * News.factor(k, k.city, good) * glut(k.world, shift)
			* dear * (1.0 - Deals.gain(k, "ol", good))))


static func _sell_unit(k: Karvon, good: String, shift: float, ordered: bool) -> int:
	var more: float = 1.0 + Deals.gain(k, "sot", good) + k.bonus.get("sell", 0.0) + Estate.seal(k, good)
	if ordered:
		more += k.world.orders.bonus + k.world.skills.muzokara.order * k.skills.muzokara
		more += k.world.rep.order_bonus if k.rank("savdogar") >= 2 else 0.0
		more += k.world.orders.promise_bonus if k.orders[k.city].promised else 0.0
	return maxi(1, floori(usual(k.world, k.city, good) * News.factor(k, k.city, good) * glut(k.world, shift)
			* (1.0 - k.world.market.seller_cut * (0.5 if Estate.inn_level(k, k.city) >= 3 else 1.0)) * more))


## The share of the purchase price that `count` units on board carry.
static func cost_of(k: Karvon, good: String, count: int) -> int:
	return roundi(float(k.paid[good]) * count / maxi(1, k.cargo[good]))
