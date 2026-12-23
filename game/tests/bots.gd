extends SceneTree
## Bots play hundreds of games and check the rules:
##   godot --headless --path game -s tests/bots.gd
## Exit code 1 if a rule is broken or the balance is off.

const GAMES := 60
const MAX_DAYS := 200

var world := Karvon.load_world()
var failed := false


func _init() -> void:
	_check_no_free_money()
	_check_same_seed()
	var random := _play_all("tasodifiy")
	var careful := _play_all("ehtiyotkor")
	var bold := _play_all("tavakkal")
	var smart := _play_all("aqlli")
	_expect(smart.won >= 90, "o'ylab o'ynagan yutishi kerak")
	_expect(random.won <= 5, "tasodifiy bosgan yutmasligi kerak")
	_expect(smart.days < careful.days, "xavfni hisoblab o'ynash eng tez yo'l bo'lishi kerak")
	_expect(careful.won >= 80, "ehtiyotkor o'yinchi ham yuta olishi kerak")
	_expect(bold.won <= 70, "qo'riqchisiz tavakkal qimmatga tushishi kerak")
	_expect(smart.safe >= 15 and smart.safe <= 85, "ikkala xil yo'l ham kerak bo'lishi kerak")
	print("NATIJA: ", "XATO BOR" if failed else "hammasi joyida")
	quit(1 if failed else 0)


func _play_all(style: String) -> Dictionary:
	var won := 0
	var days: Array[int] = []
	var attacks := 0
	var trips := 0
	var roads := {}
	var herd := 0.0
	var armed := 0.0
	for g in GAMES:
		var k := Karvon.new(world, g + 1)
		var pick := RandomNumberGenerator.new()
		pick.seed = g
		while k.day < MAX_DAYS and k.money < world.goal:
			for good: String in k.cargo:
				k.sell(good, 9999)
			if k.money >= world.goal:
				break
			var road := _turn(k, style, pick)
			if road == "":
				k.work()
				continue
			trips += 1
			roads[road] = roads.get(road, 0) + 1
			k.depart(road)
			if k.state == Karvon.State.BANDITS:
				attacks += 1
				var brave := pick.randf() < 0.5 if style == "tasodifiy" else k.win_chance() > 0.5
				if brave:
					k.fight()
				else:
					k.pay()
			k.arrive()
			if k.money < 0:
				_expect(false, "pul manfiy bo'lib qoldi")
		herd += k.camels
		armed += k.guards
		if k.money >= world.goal:
			won += 1
			days.append(k.day)
	days.sort()
	var safe := 0
	for r: String in roads:
		if world.roads[r].danger <= 15:
			safe += roads[r]
	var result := {
		"won": won * 100 / GAMES,
		"days": days[days.size() / 2] if days.size() > 0 else MAX_DAYS,
		"safe": safe * 100 / maxi(1, trips),
	}
	print("%-11s yutdi %3d%%, %3d kun, %4.1f safar, hujum %2d%%, xavfsiz yo'l %3d%%, tuya %4.1f, qo'riqchi %4.1f" % [
			style, result.won, result.days, float(trips) / GAMES, attacks * 100 / maxi(1, trips), result.safe,
			herd / GAMES, armed / GAMES])
	return result


## Loads the caravan and returns the road to take ("" = work instead).
func _turn(k: Karvon, style: String, pick: RandomNumberGenerator) -> String:
	var roads := k.roads_from(k.city)
	if style == "tasodifiy":
		var goods: Array = k.cargo.keys()
		k.buy(goods[pick.randi() % goods.size()], pick.randi_range(1, 30))
		return roads[pick.randi() % roads.size()]
	if style != "aqlli":
		roads = roads.filter(func(r: String) -> bool:
			return (world.roads[r].danger <= 15) == (style == "ehtiyotkor"))
	var best := {"rate": 0.0}
	for road: String in roads:
		for new_guards: int in ([0, 2, 5, 9] if style == "aqlli" else [0]):
			for new_camels: int in [0, 1, 3]:
				var plan := _plan(k, road, new_guards, new_camels)
				if plan.rate > best.rate:
					best = plan
	if not best.has("road"):
		return ""
	for i in best.camels:
		k.buy_camel()
	for i in best.guards:
		k.hire_guard()
	for good: String in best.load:
		k.buy(good, best.load[good])
	return best.road


## Best cargo for one road and what the trip earns a day on average. New
## camels have to pay for themselves in 40 days, new guards in 20.
func _plan(k: Karvon, road: String, new_guards: int, new_camels: int) -> Dictionary:
	var r: Dictionary = world.roads[road]
	var to: String = r.ends[1] if r.ends[0] == k.city else r.ends[0]
	var guards := k.guards + new_guards
	var camels := k.camels + new_camels
	var daily: float = camels * world.camel.feed + guards * world.guard.wage
	var purse: float = k.money - new_guards * world.guard.price - new_camels * world.camel.price - daily * r.days * 1.3
	var calm := pow(1.0 - world.market.settle_per_day, r.days) # how much of the last glut is left there
	var none := {"rate": -1.0}
	if purse <= 0.0:
		return none
	var room := camels * int(world.camel.carries)
	var space := room
	var load := {}
	var profit := 0.0
	var value := 0.0
	for _round in 200:
		var top := ""
		var top_rate := 0.0
		var top_n := 0
		for good: String in world.goods:
			if not k.in_stock(good):
				continue
			var g: Dictionary = world.goods[good]
			var n: int = load.get(good, 0)
			var here: float = g.price * world.cities[k.city][good]
			var there: float = g.price * world.cities[to][good] * (1.0 + k._shift[to][good] * calm) * 0.94
			var cost: float = k.buy_price(good) + here * g.depth * n
			var sold: float = there * (1.0 - g.depth * n)
			var step := maxi(1, int(0.03 / g.depth))
			var order := k.wanted(to, good, k.day + int(r.days)) - n
			if order > 0:
				sold = there * (1.0 + world.orders.bonus)
				step = mini(step, order)
			var gain: float = sold - cost - g.price * r.tax
			var take := mini(mini(step, int(space / g.weight)), int(purse / cost))
			if take > 0 and gain / g.weight > top_rate:
				top_rate = gain / g.weight
				top = good
				top_n = take
		if top == "":
			break
		var g: Dictionary = world.goods[top]
		purse -= (k.buy_price(top) + g.price * world.cities[k.city][top] * g.depth * load.get(top, 0)) * top_n
		profit += top_rate * g.weight * top_n
		value += g.price * top_n
		space -= int(g.weight) * top_n
		load[top] = load.get(top, 0) + top_n
	var days: float = r.days * (1.0 + world.slow_when_full * maxf(0.0, 0.5 - float(space) / room) * 2.0)
	var gang: float = (r.gang[0] + r.gang[1]) / 2.0 + value / world.bandits.extra_per_value
	var ours := pow(guards + 0.3, 1.3)
	var win := ours / (ours + pow(gang, 1.3))
	var lost_fight: float = (1.0 - win) * (value * world.bandits.plunder + 120.0) - win * gang * world.bandits.loot
	var harm := minf(maxf(world.bandits.ransom_min, value * world.bandits.ransom), lost_fight)
	profit -= days * daily + k.risk(r.danger, value, guards) / 100.0 * harm
	# Four days on top: a trip also takes the player's time in the market.
	var rate: float = profit / (days + 4.0) - new_camels * world.camel.price / 40.0 - new_guards * world.guard.price / 20.0
	return {"rate": rate, "road": road, "load": load, "guards": new_guards, "camels": new_camels}


## Buying and selling back in the same town must never earn money, not even
## while that town pays extra for the goods.
func _check_no_free_money() -> void:
	for c: String in world.cities:
		for good: String in world.goods:
			for order: int in [0, 20]:
				var k := Karvon.new(world, 7)
				k.city = c
				k.orders[c] = {"good": good, "units": order, "until": 99}
				var before := k.money
				k.sell(good, k.buy(good, 20))
				_expect(k.money <= before, "%s: %s ni olib-sotish tekin pul beryapti" % [c, good])


func _check_same_seed() -> void:
	var a := Karvon.new(world, 5)
	var b := Karvon.new(world, 5)
	for k: Karvon in [a, b]:
		k.buy("ipak", 3)
		k.depart("qum_yoli")
		if k.state == Karvon.State.BANDITS:
			k.fight()
		k.arrive()
	_expect(a.money == b.money and a.cargo == b.cargo, "bir xil boshlanish bir xil natija berishi kerak")


func _expect(ok: bool, text: String) -> void:
	if not ok:
		failed = true
		print("XATO: ", text)
