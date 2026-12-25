extends SceneTree
## Bots play the first version from the first cargo to the caravanserai with
## every choice there is, and check that nobody ever gets stuck:
##   godot --headless --path game -s tests/story.gd

const PLACES_ON_ROADS := { # quest -> road that passes it
	"1.5": "shoh_yoli", "2.5": "qizilqum", "2.7": "qizilqum", "2.8": "qizilqum",
}
const RESERVE := {"1.7": 400, "S1": 700, "S2": 900, "2.9": 0} # money left to trade with

var world := Karvon.load_world()
var failed := false
var gaps: Array[int] = []
var ends := {}
var three: Array[int] = [] # trips of the third chapter


func _init() -> void:
	var one: Array[int] = []
	var two: Array[int] = []
	var days: Array[int] = []
	var gifts := 0.0
	var runs := 0
	var slow: Array[int] = []
	for style: String in ["aqlli", "ehtiyotkor", "yangi"]:
		for cloth: String in ["rad", "rozi"]:
			for shokir: String in ["jarima", "kafolat", "ombor"]:
				for wolf: String in ["sora", "jang"]:
					for child: String in ["topdi", "kech"]:
						for explorer: bool in [false, true]:
							var plan := {"1.6": cloth, "2.6": shokir, "2.4": wolf, "2.7": child}
							var k := _play(style, plan, explorer, runs)
							runs += 1
							if not Story.is_done(k, "2.9"):
								_expect(false, "hikoya tugamadi: %s %s, kundalik: %s, pul %d, kun %d" % [style, plan, Story.journal(k), k.money, k.day])
								continue
							if style == "aqlli" and shokir == "kafolat" or runs % 9 == 0:
								_east(k, runs)
							one.append(k.log.chapter1)
							two.append(k.log.home_trips - k.log.chapter1)
							days.append(k.log.home_day)
							gifts += float(k.log.gifts) / (k.log.gifts + k.xp) / 144.0
							if style == "yangi":
								slow.append(k.log.home_trips)
	for list: Array[int] in [one, two, days, gaps, slow]:
		list.sort()
	three.sort()
	print("3-bob: %d o'yin, %s safar" % [three.size(), _spread(three)])
	_expect(three.size() >= 20 and _middle(three) >= 6 and _middle(three) <= 22, "3-bob 6–22 safar bo'lishi kerak")
	print("%d o'yin: 1-bob %s safar, 2-bob %s safar, jami %s kun, hikoyasiz ketma-ket safar %s, sovg'a ulushi %d%%, yangi o'yinchi %s safar" % [
			runs, _spread(one), _spread(two), _spread(days), _spread(gaps), gifts * 100, _spread(slow)])
	_expect(_middle(one) >= 4 and _middle(one) <= 6, "1-bob 4–6 safar bo'lishi kerak")
	_expect(_middle(two) >= 8 and _middle(two) <= 14, "2-bob 8–14 safar bo'lishi kerak")
	_expect(_middle(gaps) <= 3, "hikoya uch safardan ortiq jim turmasligi kerak")
	_expect(slow[slow.size() * 9 / 10] <= 30, "yangi o'yinchi uchun juda uzoq")
	_expect(gifts <= 0.3, "sovg'alar savdodan muhim bo'lib ketdi")
	for way: String in _unseen(): # the cave of a beaten chief is luck twice over
		_expect(_opens(way.get_slice(" ", 0), way.get_slice(" ", 1)), "hech kim bormagan yo'l: " + way)
	print("NATIJA: ", "XATO BOR" if failed else "hammasi joyida")
	quit(1 if failed else 0)


func _unseen() -> Array[String]:
	var list: Array[String] = []
	for id: String in world.story.quests:
		for e: String in world.story.quests[id].ends:
			var spec: Dictionary = world.story.quests[id].ends[e]
			if not spec.has("p") and not spec.has("fight") and not ends.has(id + " " + e):
				list.append(id + " " + e)
	return list


## What the bots do not live to see (a beaten chief, the last title) is given by
## hand: then the quest must open and this end be there to pick.
func _opens(id: String, end: String) -> bool:
	var q: Dictionary = world.story.quests[id]
	var need: Dictionary = q.get("need", {})
	if q.get("main") and not q.get("suho"):
		return false
	var k := Karvon.new(world, 1, true) if not q.get("suho") else Outlaw.begin(world, 1)
	if Outlaw.on(k):
		k.outlaw.merge({"raids": 99, "fear": 99.0}, true)
	k.flags.region = 4
	k.money = 99999
	k.flags.merge(need.get("flag_is", {}), true)
	if need.has("flag"):
		k.flags[need.flag] = true
	k.title = int(need.get("title", 0))
	for city: String in world.mulk.shops:
		if city == need.get("shop") or k.shops.size() < int(need.get("shops", 0)):
			k.shops[city] = {"level": 1, "stock": 0.0, "raw": 0}
	if need.has("fort"):
		k.fort = {"site": "qala_bog", "step": int(need.fort), "people": 5, "hands": {}, "built": {}, "food": 9.0, "store": {}, "purse": 0.0, "news": []}
	for other: String in need.get("done", []):
		k.quests[other] = {"done": true, "have": 0, "until": 0, "end": ""}
	if not id in Story.open(k, q.place):
		return false
	Story.start(k, id)
	return Story.endings(k, id).any(func(e: String) -> bool: return e == end or end in [q.ends[e].get("yes"), q.ends[e].get("no")])


func _play(style: String, plan: Dictionary, explorer: bool, seed_value: int) -> Karvon:
	var k := Karvon.new(world, seed_value + 1, true)
	var bot := Bot.new(k, style, seed_value)
	bot.skill_order = [["iztoparlik", "parvarish"], ["muzokara", "parvarish"], ["tungi_yurish", "muzokara"], []][seed_value % 4]
	var last := 0 # trips when the story moved last
	var done := 0
	while k.day < 400 and not Story.is_done(k, "2.9"):
		_scenes(k, k.city, plan, explorer)
		bot.keep = {"tuz": 30} if k.quests.get("Y6", {}).get("done") == false and k.city != "samarqand" else {}
		bot.sell_all()
		_scenes(k, k.city, plan, explorer)
		if not bot.keep.is_empty() and k.city == "xiva":
			while k.capacity() < 70 and k.money > 900 and k.buy_camel():
				pass
			if Market.buy(k, "tuz", 30) == 30: # nothing else on board, or the salt is late
				bot.travel_light("qizilqum")
				continue
		if bot.keep.get("tuz", 0) <= k.cargo.tuz and not bot.keep.is_empty() and k.city == "buxoro":
			bot.travel_light("qum_yoli")
			continue
		var now := _main_done(k)
		if now > done:
			gaps.append(k.log.trips - last)
			last = k.log.trips
			done = now
		if Story.is_done(k, "2.9"):
			break
		var road := _next_road(k)
		var through := _through(k, road, explorer)
		if k.quests.get("1.1", {}).get("done") == false:
			Market.buy(k, "qogoz", 15)
		if k.quests.get("1.3", {}).get("done") == false and k.city == "buxoro":
			Market.buy(k, "gilam", 5)
		var options := Road.options(k)
		if road != "":
			options = [road]
		elif style == "ehtiyotkor":
			var quiet := options.filter(func(r: String) -> bool: return world.map.roads[r].has("post"))
			options = quiet if not quiet.is_empty() else options
		if not bot.set_off(options, through):
			k.work()
			continue
		bot.travel(func(out: Dictionary) -> void:
			for place: String in out.places + [out.get("zone", "")]:
				_scenes(k, place, plan, explorer))
		if Story.is_done(k, "1.7") and not k.log.has("chapter1"):
			k.log.chapter1 = k.log.trips
	if Story.is_done(k, "1.7") and not k.log.has("chapter1"):
		k.log.chapter1 = k.log.trips
	k.log.home_day = k.day
	k.log.home_trips = k.log.trips
	_remember(k)
	return k


func _remember(k: Karvon) -> void:
	for id: String in k.quests:
		if k.quests[id].done:
			ends[id + " " + k.quests[id].end] = true


## The road to Shosh: a rich caravan goes east, builds in Qo'qon and comes home.
func _east(k: Karvon, number: int) -> void:
	var bot := Bot.new(k, "aqlli", number)
	var plan := {"3.2": ["jang", "tolash"][number % 2], "3.7": ["iz", "kut", "kech"][number % 3]}
	var from: int = k.log.trips
	var till := k.day + 260
	while k.day < till and not Story.is_done(k, "3.8"):
		_scenes(k, k.city, plan, false)
		bot.sell_all()
		if Story.is_done(k, "3.5b") and not Story.is_done(k, "3.6"):
			Market.buy(k, "ipak", 6)
		elif Story.is_done(k, "3.5") and k.title >= int(world.mulk.inn_title) and Estate.inn_level(k, "qoqon") == 0: # saves for the one thing that is asked for
			if k.city == "qoqon":
				Estate.build_inn(k)
		else:
			bot.invest()
		_scenes(k, k.city, plan, false)
		if Story.is_done(k, "3.8"):
			break
		var goal := ""
		if not Story.is_done(k, "3.3"):
			goal = "toshkent"
		elif not Story.is_done(k, "3.3b"):
			goal = "qoqon" if k.city == "toshkent" else "toshkent"
		elif not Story.is_done(k, "3.4"):
			goal = "toshkent"
		elif not Story.is_done(k, "3.6"):
			goal = "qoqon" if k.city != "qoqon" else "" # until there is money for the inn
		elif not Story.is_done(k, "3.7"):
			goal = "toshkent" if k.city == "qoqon" else "qoqon"
		else:
			goal = "samarqand"
		var options := Road.options(k)
		if goal != "":
			var next: String = Land.route(world.map, k.city, goal, k.open_cities())[0]
			options = options.filter(func(r: String) -> bool: return Road.other_end(k, r) == next)
		var through: Array = ["konsoy"] if options == ["qamchiq_yoli"] and Story.is_done(k, "3.3") and not Story.is_done(k, "3.3b") else []
		if not bot.set_off(options, through):
			k.work()
			continue
		bot.travel(func(out: Dictionary) -> void:
			for place: String in out.places:
				_scenes(k, place, plan, false))
	_expect(Story.is_done(k, "3.8"), "3-bob tugamadi: %s, kundalik: %s, pul %d, martaba %d, kun %d" % [plan, Story.journal(k), k.money, k.title, k.day])
	if Story.is_done(k, "3.8"):
		three.append(k.log.trips - from)
	_remember(k)


## Plays every scene that can begin here.
func _scenes(k: Karvon, place: String, plan: Dictionary, explorer: bool) -> void:
	if place == "" or (k.state != Karvon.State.TOWN and k.state != Karvon.State.ROAD and k.state != Karvon.State.WARNING and k.state != Karvon.State.EVENT):
		return
	for id: String in Story.open(k, place):
		var q: Dictionary = world.story.quests[id]
		if not q.get("main") and id != "2.4" and id != "1.2" and id != "2.3" and not explorer:
			continue
		var price: int = int(q.get("need", {}).get("money", k.flags.qarz if id == "1.7" else 0))
		if price > 0 and k.money < price + RESERVE.get(id, 300):
			continue
		Story.start(k, id)
		var open := Story.endings(k, id)
		if open.is_empty():
			continue
		var end: String = plan.get(id, open[0])
		if id == "1.2" and explorer:
			end = "aylanish"
		var hidden: bool = q.ends.has(end) and q.ends[end].get("hidden", false) # a trail that was lost
		Story.finish(k, id, end if end in open or hidden else open[0])
		if id == "1.7":
			k.log.chapter1 = k.log.trips


func _main_done(k: Karvon) -> int:
	return k.quests.keys().filter(func(id: String) -> bool:
		return k.quests[id].done and (world.story.quests[id].get("main", false) or id == "2.4")).size()


## Where the story leads next, "" if it only waits for money.
func _next_road(k: Karvon) -> String:
	if k.quests.get("1.1", {}).get("done") == false:
		return "shoh_yoli" if k.city == "samarqand" else ""
	if k.quests.get("1.3", {}).get("done") == false:
		return "qum_yoli"
	if k.quests.get("Y6", {}).get("done") == false and k.cargo.tuz >= 30:
		return "qizilqum" if k.city == "xiva" else "qum_yoli"
	for id: String in ["1.5", "2.5", "2.7", "2.8"]:
		if Story.is_done(k, id):
			continue
		var need: Dictionary = world.story.quests[id].need
		var ready := Effects.fits(k, need)
		if ready:
			var road: String = PLACES_ON_ROADS[id]
			if road in Road.options(k):
				return road
			return "qum_yoli" if k.city == "samarqand" else ""
	return ""


func _through(k: Karvon, road: String, explorer: bool) -> Array:
	var list := []
	if road == "qizilqum":
		if Effects.fits(k, world.story.quests["2.7"].need) and not Story.is_done(k, "2.7"):
			list.append("oq_tepa")
		if k.clues.size() >= 2 and not Story.is_done(k, "2.8"):
			list.append("qirq_tuya")
	elif road == "qum_yoli" and explorer:
		if not k.quests.has("Y1") and k.city == "samarqand":
			list.append("qarnob_ovuli")
		if Effects.fits(k, world.story.quests["J1"].need) and not k.quests.has("J1"):
			list.append("benetnash_jari")
	return list


func _spread(list: Array[int]) -> String:
	return "%d (%d–%d)" % [_middle(list), list[list.size() / 10], list[list.size() * 9 / 10]] if not list.is_empty() else "-"


func _middle(list: Array[int]) -> int:
	return list[list.size() / 2] if not list.is_empty() else 0


func _expect(ok: bool, text: String) -> void:
	if not ok:
		failed = true
		print("XATO: ", text)
