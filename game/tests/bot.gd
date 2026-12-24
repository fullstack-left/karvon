class_name Bot
extends RefCounted
## A player made of code. It knows only what a player can know: prices it has
## seen, news it has heard, chances the game shows.
## styles: "aqlli" weighs everything, "ehtiyotkor" keeps to the safe roads,
## "tavakkal" takes the short ones without guards, "yangi" is a beginner who
## knows two goods, forgets the rest and guesses a lot, "tasodifiy" just taps.

var k: Karvon
var w: Dictionary
var style: String
var pick := RandomNumberGenerator.new()
var skill_order: Array = ["iztoparlik", "parvarish", "muzokara", "tungi_yurish"]
var deaf := false # ignores the news it hears
var shakes := true # uses the handshake
var loads := {} # good -> trips it was carried on
var roads := {} # road -> trips
var streak := 0 # longest run of trips on one road
var villages := 0.0 # worth of what the villages bought
var spare := 0 # money the plans must leave in the purse
var keep := {} # good -> units not to be sold on the way
var _last := ""
var _run := 0
var _zones := {}


func _init(karvon: Karvon, how: String, seed_value: int) -> void:
	k = karvon
	w = karvon.world
	style = how
	pick.seed = seed_value


# --- in town ----------------------------------------------------------------

func sell_all() -> void:
	if style == "aqlli" and shakes:
		_shake_sale()
	for good: String in k.cargo:
		Market.sell(k, good, maxi(0, k.cargo[good] - keep.get(good, 0)))
	Deals.pay_credit(k)
	for skill: String in skill_order:
		while k.learn(skill):
			pass


## Puts money to work: workshops, inns and arms, as long as enough is left to
## trade with, and takes along what is ready.
func invest() -> void:
	Estate.take_purse(k)
	var shop: Dictionary = w.mulk.shops.get(k.city, {})
	if shop.has("raw") and k.shops.has(k.city):
		Market.buy(k, shop.raw, int(w.mulk.raw_most) * Estate.shop_level(k, k.city) - int(k.shops[k.city].raw))
		Estate.supply(k, 999)
	if k.money > Estate.shop_price(k, k.city) * 1.5:
		Estate.build_shop(k)
	if k.money > Estate.inn_price(k, k.city) * 1.6:
		Estate.build_inn(k)
	for kind: String in w.mulk.arms:
		if k.money > Estate.arms_price(k, kind) * 3:
			Estate.arm(k, kind)
	if k.shops.has(k.city):
		Estate.fetch(k, int(k.capacity() * 0.6 / w.goods[shop.gives].weight))
	while Estate.rise(k):
		pass


## Loads up for one of `options` and leaves. False: nothing pays, better work.
func set_off(options: Array, through: Array = []) -> bool:
	if style == "tasodifiy":
		var goods: Array = k.cargo.keys()
		Market.buy(k, goods[pick.randi() % goods.size()], pick.randi_range(1, 30))
		return _go(options[pick.randi() % options.size()], through)
	while k.is_broke() and k.camels > 3 and k.sell_camel():
		pass
	if style == "yangi" and pick.randf() < 0.3:
		options = [options[pick.randi() % options.size()]]
	var best := {"rate": -1e9}
	for road: String in options:
		for new_guards: int in {"aqlli": [0, 2, 5, 9], "yangi": [0, 1]}.get(style, [0]):
			for new_camels: int in ([0, 1] if style == "yangi" else [0, 1, 3]):
				for new_carts: int in ([0, 1] if style in ["aqlli", "ehtiyotkor"] and new_camels == 0 else [0]):
					var plan := _plan(road, new_guards, new_camels, new_carts)
					if plan.rate > best.rate:
						best = plan
	if best.rate <= 0.0 and through.is_empty() and options.size() > 1:
		return false
	if not best.has("road"):
		return _go(options[0], through)
	for i in best.camels:
		k.buy_camel()
	for i in best.carts:
		Beasts.buy(k, "arava")
	for i in best.guards:
		k.hire_guard()
	_load(best)
	for i in k.loads.size():
		if best.freight and k.loads[i].to == best.to:
			Deals.take_load(k, i)
			break
	while Road.preview(k, best.road, through).thirst > 0 and k.money > 200 and k.buy_skin():
		pass
	return _go(best.road, through)


## Leaves at once with what is on board.
func travel_light(road: String) -> void:
	_go(road, [])
	travel()


func _go(road: String, through: Array) -> bool:
	roads[road] = roads.get(road, 0) + 1
	_run = _run + 1 if road == _last else 1
	_last = road
	streak = maxi(streak, _run)
	for good: String in k.cargo:
		if k.cargo[good] > 0:
			loads[good] = loads.get(good, 0) + 1
	_errands(road)
	return Road.depart(k, road, through)


func _load(plan: Dictionary) -> void:
	var top := ""
	for good: String in plan.load:
		if top == "" or plan.load[good] * w.goods[good].price > plan.load[top] * w.goods[top].price:
			top = good
	if top != "" and shakes and style == "aqlli":
		_shake("ol", top)
	for good: String in plan.load:
		var order: Dictionary = k.orders.get(plan.to, {})
		if style != "yangi" and order.get("good") == good and plan.load[good] >= order.units and k.day + plan.days <= order.until:
			Deals.promise(k, plan.to)
		var got := Market.buy(k, good, plan.load[good])
		if got < plan.load[good] and style == "aqlli":
			Deals.buy_on_credit(k, good, plan.load[good] - got)
	if top != "" and style == "aqlli" and k.fullness() < 0.5:
		Deals.buy_on_credit(k, top, 30)


## Best cargo for one road and what the trip earns a day on average. New
## camels have to pay for themselves in 40 days, new guards in 20.
func _plan(road: String, new_guards: int, new_camels: int, new_carts := 0) -> Dictionary:
	var to := Road.other_end(k, road)
	var guards := k.guards + new_guards
	var camels := mini(k.camels + new_camels, k.camels_max())
	var zones := _zones_of(road)
	var days := zones.size()
	var cart: Dictionary = w.beasts.arava
	var carts := mini(k.beasts.arava + new_carts, int(cart.max))
	var room := camels * k.camel_carries() + carts * int(cart.carries)
	var daily: float = camels * w.camel.feed + carts * cart.feed + guards * w.guard.wage
	var wheels := 1.0 # how many times longer the way is on wheels
	if carts > 0:
		wheels = 0.0
		for z: Dictionary in zones:
			wheels += 1.0 / z.get("wheels", 1.0) / zones.size()
	var purse: float = k.money - spare - new_guards * w.guard.price - (camels - k.camels) * k.camel_price() - (carts - k.beasts.arava) * cart.price - daily * days * 1.3
	if purse <= 0.0:
		return {"rate": -1e9}
	var toll: float = Deals.toll_rate(k, road) if w.map.roads[road].has("post") else 0.0
	var known := to in Deals.known_orders(k)
	var offers := []
	for good: String in k.open_goods():
		if not Market.in_stock(k, good):
			continue
		var g: Dictionary = w.goods[good]
		offers.append({
			"good": good, "weight": int(g.weight), "depth": g.depth, "worth": g.price, "n": 0,
			"here": float(Market.buy_price(k, good)), "slope": Market.usual(w, k.city, good) * g.depth,
			"there": _guess(to, good, k.day + days) * 0.94,
			"order": Market.wanted(k, to, good, k.day + days) if known else 0,
			"step": maxi(1, int(0.03 / g.depth)),
		})
	if style == "yangi":
		offers.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.there / a.here > b.there / b.here)
		offers.resize(mini(2, offers.size()))
	var space := room - k.load_weight()
	var profit := 0.0
	var value := 0.0
	var heat := 0.0
	for _round in 200:
		var top := {}
		var top_rate := 0.0
		var top_n := 0
		for o: Dictionary in offers:
			var cost: float = o.here + o.slope * o.n
			var sold: float = o.there * (1.0 - o.depth * maxi(0, o.n - o.order))
			var step: int = o.step
			if o.order > o.n:
				sold = o.there * (1.0 + w.orders.bonus)
				step = mini(step, o.order - o.n)
			var gain: float = sold - cost - o.worth * toll
			var take := mini(mini(step, int(space / o.weight)), int(purse / cost))
			if take > 0 and gain / o.weight > top_rate:
				top_rate = gain / o.weight
				top = o
				top_n = take
		if top.is_empty():
			break
		purse -= (top.here + top.slope * top.n) * top_n
		profit += top_rate * top.weight * top_n
		value += top.worth * top_n
		heat += top.worth * top_n * w.goods[top.good].heat
		space -= top.weight * top_n
		top.n += top_n
	var load := {}
	for o: Dictionary in offers:
		if o.n > 0:
			load[o.good] = o.n
	var freight := false
	for f: Dictionary in k.loads:
		if f.to == to and f.weight <= space and k.day + ceili(days * 1.15) <= f.until and k.freight.is_empty():
			var slower: float = w.slow_when_full * 2.0 * (maxf(0.0, 0.5 - float(space - f.weight) / room) - maxf(0.0, 0.5 - float(space) / room))
			if f.pay * 0.9 > slower * days * (daily + profit / (days + 4.0)):
				freight = true
				profit += f.pay * 0.9
				space -= f.weight
	var slow: float = wheels * (1.0 + w.slow_when_full * maxf(0.0, 0.5 - float(space) / room) * 2.0)
	var safe := 1.0
	var gang: float = 4.0 + value / w.bandits.extra_per_value
	for z: Dictionary in zones:
		if z.danger > 0:
			safe *= pow(1.0 - Road.risk(k, _danger(z), heat, guards) / 100.0, slow / z.days)
	var win := pow(guards + 0.3, 1.3) / (pow(guards + 0.3, 1.3) + pow(gang, 1.3)) + 0.1
	var lost_fight: float = (1.0 - win) * (value * w.bandits.plunder + 120.0) - win * gang * w.bandits.loot
	var harm := minf(maxf(w.bandits.ransom_min, value * (w.bandits.ransom - w.bandits.ransom_less * win)), lost_fight)
	profit -= days * slow * daily + (1.0 - safe) * harm
	for v: String in w.villages: # the last thing heard from a village on this road
		var a: Dictionary = k.asks.get(v, {})
		if v in w.map.roads[road].via and load.has(a.get("good", "")):
			profit += mini(a.units, load[a.good]) * maxf(0.0, a.price - _guess(to, a.good, k.day + days) * 0.9)
	# Four days on top: a trip also takes the player's time in the market.
	var rate: float = profit / (days * slow + 4.0) - (camels - k.camels) * k.camel_price() / 40.0 - (carts - k.beasts.arava) * cart.price / 40.0 - new_guards * w.guard.price / 20.0
	return {"rate": rate, "road": road, "to": to, "days": ceili(days * slow), "load": load, "guards": new_guards, "camels": camels - k.camels, "carts": carts - k.beasts.arava, "freight": freight}


func _guess(city: String, good: String, on_day: int) -> float:
	if not deaf:
		return Market.estimate(k, city, good, on_day)
	return Market.usual(w, city, good) * Market.glut(w, k.shift[city][good] * pow(0.88, on_day - k.day))


func _danger(zone: Dictionary) -> float:
	return zone.danger if deaf else Road.danger(k, zone)


func _zones_of(road: String) -> Array:
	var key := k.city + road
	if not _zones.has(key):
		var line := Land.path(w.map, road, k.city)
		var list := []
		for i in ceili((Land.length(line) - Road.SLACK) / w.map.speed):
			list.append(Land.zone(w.map, Land.point(line, minf((i + 0.5) * w.map.speed, Land.length(line)))))
		_zones[key] = list
	return _zones[key]


# --- the handshake ----------------------------------------------------------

func _shake_sale() -> void:
	var top := ""
	var most := 0
	for good: String in k.cargo:
		var n := Market.sellable(k, good)
		var sum: int = Market.quote(k, "sot", good, n).total if n > 0 else 0
		if sum > most:
			most = sum
			top = good
	if top != "" and most > k.money + 200:
		_shake("sot", top)


## Asks for what is worth most on average, given the merchant's face.
func _shake(side: String, good: String) -> void:
	var mood := Deals.shake(k, side, good)
	if mood < 0:
		return
	var low: int = int(w.haggle.moods[mood][0]) + k.skills.muzokara
	var high: int = int(w.haggle.moods[mood][1]) + k.skills.muzokara
	while k.haggle.tries > 0:
		var best := [0.0, int(w.haggle.asks[0])]
		for a: float in w.haggle.asks:
			var hope := clampf((high - a + 1.0) / (high - low + 1.0), 0.0, 1.0) * a
			if hope > best[0]:
				best = [hope, int(a)]
		if Deals.ask(k, best[1]) == "ha":
			return
		high = best[1] - 1


# --- on the road ------------------------------------------------------------

## Plays one trip to its end. `at_place` is told every place passed.
func travel(at_place := Callable()) -> void:
	for _day in 60:
		if k.state == Karvon.State.TOWN:
			return
		var out := Road.next_day(k)
		for place: String in out.places:
			var a: Dictionary = k.asks.get(place, {})
			if not a.is_empty() and a.price > _guess(k.trip.get("to", k.city), a.good, k.day + 1) * 0.9:
				villages += k.world.goods[a.good].price * Deals.sell_to_village(k, place)
		if at_place.is_valid():
			at_place.call(out)
		_seek()
		while k.state in [Karvon.State.WARNING, Karvon.State.BANDITS, Karvon.State.EVENT]:
			if k.state == Karvon.State.EVENT:
				_answer()
			else:
				_meet()
	push_error("safar tugamadi")


## Errands that lie beside this road cost half a day each.
func _seek() -> void:
	for s: Array in Board.spots(k):
		var job: Dictionary = s[0]
		if job.road != k.trip.get("road") or k.trip.days != 2 or k.state != Karvon.State.ROAD or int(job.get("rest", 0)) > k.day:
			continue
		Road.delay(k, k.world.map.speed * 0.5)
		if job.kind == "ov":
			Board.raided(k, job, pick.randf() < Bandits.duel_chance(k, int(job.size)))
		elif job in k.jobs:
			Board.found(k, job, 1.0 if pick.randf() < 0.7 else 0.5)


## What the board offers and the chosen road can do.
func _errands(road: String) -> void:
	for job: Dictionary in Board.offers(k).duplicate():
		if job.kind in ["xat", "kuzatuv"] and job.to == Road.other_end(k, road) or job.kind in ["ov", "qidiruv", "xazina"] and job.road == road:
			if job.kind != "xat" or Road.preview(k, road).days <= job.days:
				Board.take(k, job)


func _answer() -> void:
	if k.event.has("offer"):
		Events.take_offer(k, 99 if style != "tasodifiy" else pick.randi_range(0, 9))
		return
	var list := Events.choices(k)
	var open := range(list.size()).filter(func(i: int) -> bool: return list[i].open)
	if style in ["tasodifiy", "yangi"] or k.event.has("quiz"):
		Events.choose(k, open[pick.randi() % open.size()])
	elif k.event.id == "V01" and k.water < 2.0:
		Events.choose(k, 1)
	else:
		Events.choose(k, open[0])


func _meet() -> void:
	if style == "tasodifiy":
		if k.state == Karvon.State.WARNING:
			Bandits.brace(k)
		elif pick.randf() < 0.5:
			Bandits.fight(k)
		else:
			Bandits.pay(k)
		return
	if k.state == Karvon.State.WARNING:
		k.gang.brace = true
		var stand := maxf(_fight_worth(), -float(Bandits.ransom(k)))
		k.gang.brace = false
		var caught := maxf(_fight_worth(), -float(Bandits.ransom(k)))
		var chance := Bandits.dodge_chance(k)
		if (1.0 - chance) * caught - 0.5 * (k.feed() + k.wages() + 30.0) > stand:
			Bandits.dodge(k)
		else:
			Bandits.brace(k)
		return
	Bandits.talk(k)
	var fight := _fight_worth()
	var price := -float(Bandits.ransom(k))
	var run := -1e9
	if not k.gang.fled:
		run = 0.0
		var drop := Bandits.ballast(k)
		for good: String in drop:
			run -= drop[good] * w.goods[good].price
		run += (1.0 - Bandits.flee_chance(k)) * maxf(price, fight - 60.0) * 0.7
	if run > fight and run > price:
		Bandits.flee(k)
	elif fight > price:
		Bandits.fight(k)
	else:
		Bandits.pay(k)


func _fight_worth() -> float:
	var p := Bandits.win_chance(k)
	var b: Dictionary = w.bandits
	return p * k.gang.size * b.loot - (1.0 - p) * (k.cargo_value() * b.plunder + 120.0 + k.guards * 12.0)
