class_name Karvon
extends RefCounted
## The rules of the game without any graphics. The 3D road, the market screen
## and the test bots all play through this one class, so a rule exists once.
## Every number lives in data/world.json.
##
## One trip: buy() / sell() -> preview() -> depart() -> [bandits: pay() or
## fight()] -> arrive().

enum State { TOWN, ROAD, BANDITS }

var world: Dictionary
var rng := RandomNumberGenerator.new()
var state := State.TOWN
var city: String
var money: int
var day := 1
var camels: int
var guards: int
var cargo := {} # good -> units
var trip := {} # what depart() decided: road, to, days, bandits_at, gang
var orders := {} # city -> {good, units, until}: a town pays extra till that day
var _shift := {} # city -> good -> how far trading and news moved the price


static func load_world(path := "res://data/world.json") -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(path))


func _init(world_data: Dictionary, seed_value := 0) -> void:
	world = world_data
	rng.seed = seed_value
	city = world.start.city
	money = int(world.start.money)
	camels = int(world.start.camels)
	guards = int(world.start.guards)
	for good: String in world.goods:
		cargo[good] = 0
	for c: String in world.cities:
		_shift[c] = {}
		for good: String in world.goods:
			_shift[c][good] = 0.0


# --- market -----------------------------------------------------------------

## What one more unit costs here now.
func buy_price(good: String) -> int:
	return maxi(1, roundi(_market(city, good)))


## What the next unit sold here brings: a little less than it costs to buy,
## more while the town has an order open for it.
func sell_price(good: String) -> int:
	var bonus: float = world.orders.bonus if wanted(city, good) > 0 else 0.0
	return maxi(1, floori(_market(city, good) * (1.0 - world.market.seller_cut) * (1.0 + bonus)))


## Units the town's order still asks for. The deadline is what makes the short,
## dangerous road worth taking: without it the safe one always won.
func wanted(where: String, good: String, on_day := day) -> int:
	var o: Dictionary = orders.get(where, {})
	return o.units if o.get("good") == good and on_day <= o.until else 0


## A town that pays extra for something has none of it to sell.
func in_stock(good: String) -> bool:
	return wanted(city, good) == 0


## Buys up to `count`, as far as the money and the camels allow. Returns units bought.
func buy(good: String, count: int) -> int:
	var done := 0
	while state == State.TOWN and in_stock(good) and done < count and money >= buy_price(good) \
			and load_weight() + int(world.goods[good].weight) <= capacity():
		money -= buy_price(good)
		cargo[good] += 1
		_shift[city][good] += world.goods[good].depth
		done += 1
	return done


## Sells up to `count`. Each unit sold pushes the price down. Returns units sold.
func sell(good: String, count: int) -> int:
	var done := 0
	while state == State.TOWN and done < count and cargo[good] > 0:
		money += sell_price(good)
		cargo[good] -= 1
		if wanted(city, good) > 0:
			orders[city].units -= 1
		else:
			_shift[city][good] -= world.goods[good].depth
		done += 1
	return done


func buy_camel() -> bool:
	return _hire("camels", int(world.camel.price))


func hire_guard() -> bool:
	return _hire("guards", int(world.guard.price))


## A few days' work in the caravanserai: nobody is ever stuck without money.
func work() -> void:
	if state == State.TOWN:
		money += int(world.work.pay)
		_pass_days(int(world.work.days))


# --- the road ---------------------------------------------------------------

func roads_from(from: String) -> Array[String]:
	var list: Array[String] = []
	for road: String in world.roads:
		if from in world.roads[road].ends:
			list.append(road)
	return list


## What the player sees before choosing: {to, days, cost, tax, risk (percent)}.
func preview(road: String) -> Dictionary:
	var r: Dictionary = world.roads[road]
	var fullness := float(load_weight()) / capacity()
	var days := ceili(r.days * (1.0 + world.slow_when_full * maxf(0.0, fullness - 0.5) * 2.0))
	return {
		"to": r.ends[1] if r.ends[0] == city else r.ends[0],
		"days": days,
		"cost": days * (camels * int(world.camel.feed) + guards * int(world.guard.wage)),
		"tax": roundi(cargo_value() * r.tax),
		"risk": roundi(risk(r.danger, cargo_value(), guards)),
	}


## Chance of an attack in percent. Rich cargo draws bandits, guards keep them
## off; both level out, so late in the game the road never becomes hopeless.
func risk(danger: float, value: float, guard_count: int) -> float:
	var r: Dictionary = world.risk
	var greed: float = 0.5 + value / (value + r.rich_cargo)
	var cover: float = r.guards_max_cut * guard_count / (guard_count + r.guards_half)
	return clampf(danger * greed * (1.0 - cover), r.min, r.max)


## Leaves town. The scene plays the trip and stops at trip.bandits_at (0..1 of
## the way, -1 = nobody comes). A trip is never refused: without money for the
## wages the guards walk off, and without money for feed it takes longer.
func depart(road: String) -> void:
	var plan := preview(road)
	if money < plan.cost + plan.tax and guards > 0:
		guards = 0
		plan = preview(road)
	if money < plan.cost + plan.tax:
		plan.days += 2
	money = maxi(0, money - plan.cost - plan.tax)
	trip = {"road": road, "to": plan.to, "days": plan.days, "bandits_at": -1.0, "gang": 0}
	state = State.ROAD
	if rng.randf() * 100.0 < plan.risk:
		var gang: Array = world.roads[road].gang
		trip.gang = rng.randi_range(int(gang[0]), int(gang[1])) \
				+ int(cargo_value() / world.bandits.extra_per_value)
		trip.bandits_at = rng.randf_range(0.3, 0.8)
		state = State.BANDITS


func ransom() -> int:
	return maxi(int(world.bandits.ransom_min), roundi(cargo_value() * world.bandits.ransom))


## Pays the bandits off; what the purse lacks they take in goods.
func pay() -> void:
	var price := ransom()
	if money >= price:
		money -= price
	else:
		_lose_cargo(world.bandits.ransom * 1.25)
	state = State.ROAD


func win_chance() -> float:
	var ours := pow(guards + 0.3, 1.3)
	return ours / (ours + pow(trip.gang, 1.3))


## Returns true if the guards won. A lost fight hurts but never ends the game.
func fight() -> bool:
	var won := rng.randf() < win_chance()
	if won:
		money += int(trip.gang * world.bandits.loot)
		if guards > 0 and rng.randf() < 0.3:
			guards -= 1
	else:
		_lose_cargo(world.bandits.plunder)
		guards -= ceili(guards * 0.3)
		if camels > 2 and rng.randf() < 0.5:
			camels -= 1
	state = State.ROAD
	return won


func arrive() -> void:
	_pass_days(trip.days)
	city = trip.to
	state = State.TOWN


# --- totals -----------------------------------------------------------------

func capacity() -> int:
	return camels * int(world.camel.carries)


func load_weight() -> int:
	var sum := 0
	for good: String in cargo:
		sum += cargo[good] * int(world.goods[good].weight)
	return sum


## Worth of the cargo at everyday prices.
func cargo_value() -> float:
	var sum := 0.0
	for good: String in cargo:
		sum += cargo[good] * world.goods[good].price
	return sum


# --- inside -----------------------------------------------------------------

func _market(where: String, good: String) -> float:
	return world.goods[good].price * world.cities[where][good] * maxf(0.2, 1.0 + _shift[where][good])


func _hire(what: String, price: int) -> bool:
	if state != State.TOWN or money < price:
		return false
	money -= price
	set(what, get(what) + 1)
	return true


func _lose_cargo(share: float) -> void:
	for good: String in cargo:
		cargo[good] -= ceili(cargo[good] * share)


## Prices drift back to normal and wander a little with the news; now and then
## a town posts an order for something it does not make itself.
func _pass_days(days: int) -> void:
	for i in days:
		day += 1
		for c: String in _shift:
			for good: String in _shift[c]:
				_shift[c][good] = _shift[c][good] * (1.0 - world.market.settle_per_day) \
						+ rng.randfn(0.0, world.market.news)
			if orders.has(c) and (day > orders[c].until or orders[c].units <= 0):
				orders.erase(c)
			if not orders.has(c) and rng.randf() < 1.0 / world.orders.every_days:
				_post_order(c)


func _post_order(where: String) -> void:
	var goods: Array = world.goods.keys().filter(
			func(good: String) -> bool: return world.cities[where][good] >= 1.0)
	orders[where] = {
		"good": goods[rng.randi() % goods.size()],
		"units": rng.randi_range(int(world.orders.units[0]), int(world.orders.units[1])),
		"until": day + rng.randi_range(int(world.orders.lasts[0]), int(world.orders.lasts[1])),
	}
