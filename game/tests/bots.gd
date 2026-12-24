extends SceneTree
## Bots trade for hundreds of games and check the balance:
##   godot --headless --path game -s tests/bots.gd
## Exit code 1 if something is off.

const GAMES := 40
const MAX_DAYS := 200

var world := Karvon.load_world()
var failed := false


func _init() -> void:
	var random := _play_all("tasodifiy")
	var careful := _play_all("ehtiyotkor")
	var bold := _play_all("tavakkal")
	var smart := _play_all("aqlli")
	var deaf := _play_all("aqlli", func(b: Bot) -> void: b.deaf = true, "karquloq")
	var mute := _play_all("aqlli", func(b: Bot) -> void: b.shakes = false, "qo'l tashlamas")
	_expect(smart.won >= 90, "o'ylab o'ynagan yutishi kerak")
	_expect(random.won <= 5, "tasodifiy bosgan yutmasligi kerak")
	_expect(careful.won >= 80, "ehtiyotkor o'yinchi ham yuta olishi kerak")
	_expect(smart.days < careful.days, "xavfni hisoblab o'ynash eng tez yo'l bo'lishi kerak")
	_expect(bold.days > smart.days * 1.08, "qo'riqchisiz tavakkal sekinroq bo'lishi kerak")
	_expect(smart.safe >= 7 and smart.safe <= 85, "ikkala xil yo'l ham kerak bo'lishi kerak")
	_expect(deaf.days > smart.days, "yangiliklarni eshitgan foyda ko'rishi kerak")
	_expect(mute.days >= smart.days, "qo'l tashlash foyda berishi kerak")
	_expect(smart.attacks >= 12 and smart.attacks <= 35, "hujum juda ko'p ham, juda kam ham bo'lmasin")
	for good: String in Karvon.new(world, 1).open_goods():
		_expect(smart.loads.get(good, 0) >= 10, "keraksiz mol: " + good)
	print("NATIJA: ", "XATO BOR" if failed else "hammasi joyida")
	quit(1 if failed else 0)


func _play_all(style: String, tune := Callable(), title := "") -> Dictionary:
	var days: Array[int] = []
	var trips := 0
	var attacks := 0
	var events := 0
	var streaks: Array[int] = []
	var roads := {}
	var loads := {}
	var herd := 0.0
	var armed := 0.0
	var carts := 0.0
	for g in GAMES:
		var k := Karvon.new(world, g + 1)
		var bot := Bot.new(k, style, g)
		if tune.is_valid():
			tune.call(bot)
		while k.day < MAX_DAYS:
			bot.sell_all()
			if k.money >= world.goal:
				break
			if not bot.set_off(_roads(k, style)):
				k.work()
				continue
			bot.travel()
			_expect(k.money >= 0 and k.guards >= 0 and k.camels >= 2, "manfiy son paydo bo'ldi")
		trips += k.log.trips
		attacks += k.log.attacks
		events += k.log.events
		herd += k.camels
		armed += k.guards
		carts += k.beasts.arava
		streaks.append(bot.streak)
		for r: String in bot.roads:
			roads[r] = roads.get(r, 0) + bot.roads[r]
		for good: String in bot.loads:
			loads[good] = loads.get(good, 0) + bot.loads[good]
		if k.money >= world.goal:
			days.append(k.day)
	var mean := 0.0
	for d in days:
		mean += float(d) / days.size()
	days.sort()
	streaks.sort()
	var safe: int = roads.get("shoh_yoli", 0) + roads.get("daryo_yoli", 0)
	for good: String in loads:
		loads[good] = loads[good] * 100 / maxi(1, trips)
	var result := {
		"won": days.size() * 100 / GAMES, "days": mean if days.size() * 2 >= GAMES else float(MAX_DAYS),
		"safe": safe * 100 / maxi(1, trips), "attacks": attacks * 100 / maxi(1, trips), "loads": loads,
	}
	print("%-14s yutdi %3d%%, %5.1f kun, %4.1f safar, hujum %2d%%, voqea %4.1f, xavfsiz %3d%%, bir yo'lda ketma-ket %d, tuya %4.1f, qo'riqchi %4.1f, mollar %s" % [
			title if title != "" else style, result.won, result.days, float(trips) / GAMES, result.attacks,
			float(events) / GAMES, result.safe, streaks[streaks.size() / 2], herd / GAMES, armed / GAMES, loads])
	return result


func _roads(k: Karvon, style: String) -> Array:
	var roads := Road.options(k)
	if style == "ehtiyotkor":
		return roads.filter(func(r: String) -> bool: return world.map.roads[r].has("post"))
	if style == "tavakkal":
		return roads.filter(func(r: String) -> bool: return not world.map.roads[r].has("post"))
	return roads


func _expect(ok: bool, text: String) -> void:
	if not ok:
		failed = true
		print("XATO: ", text)
