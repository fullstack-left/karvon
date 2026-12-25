extends SceneTree
## The free ride keeps the promises of the map: as many days, as much danger,
## the toll post, the wells and the gates (task 2.9).

const TICK := 2.0 # seconds

var world := Karvon.load_world()
var bad := 0


func _initialize() -> void:
	_same_days()
	_same_danger()
	_post()
	_shelter()
	_gates_and_lands()
	_ferry()
	_saves()
	print("NATIJA: hammasi joyida" if bad == 0 else "XATO: %d ta" % bad)
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		if bad < 15:
			print("XATO: ", what)


## Rides along a road to its end. Every attack and event is waved through.
func _ride(k: Karvon, road: String, seen: Dictionary = {}) -> Dictionary:
	var clock := Clock.new()
	var trip := Journey.new(k, clock)
	var line := Land.path(world.map, road, k.city)
	var log := {"days": 0, "attacks": 0, "events": 0, "came": [], "found": [], "town": "", "post": 0, "ferry": 0}
	trip.day_over.connect(func(out: Dictionary) -> void:
		log.days += 1
		log.attacks += int(out.has("attack"))
		log.events += int(out.has("event"))
		if out.has("attack"):
			k.gang = {}
			k.state = Karvon.State.ROAD
			k.calm_until = 0
		if out.has("event"):
			k.event = {}
			k.state = Karvon.State.ROAD)
	trip.came.connect(func(id: String) -> void: log.came.append(id))
	trip.found.connect(func(id: String) -> void: log.found.append(id))
	trip.post_near.connect(func(_id: String) -> void: log.post += 1)
	trip.ferry_near.connect(func(_id: String) -> void: log.ferry += 1)
	trip.at_gate.connect(func(id: String) -> void: log.town = id)
	var pos := trip.leave(Land.point(line, 200.0))
	var time := 0.0
	while log.town == "" and time < 3000.0:
		var along: float = Land.nearest(line, pos).along
		pos = pos.move_toward(Land.point(line, along + 12.0), trip.speed() * TICK)
		clock.step(TICK)
		trip.move(pos)
		time += TICK
	if log.town != "":
		Road.enter(k, log.town)
	seen.merge(log, true)
	return log


func _same_days() -> void:
	for road: String in world.map.roads:
		for town: String in world.map.roads[road].ends:
			for load: int in [0, 40]:
				var k := Karvon.new(world, 5)
				k.flags.region = 4
				k.city = town
				k.money = 100000
				k.skins = 5
				k.water = 8
				k.cargo.qogoz = load
				var days: int = Road.preview(k, road).days
				var money := k.money
				var log := _ride(k, road)
				_check(log.town == Road.other_end(k, road) or k.city != town, "%s: shaharga yetmadi" % road)
				_check(absi(log.days - days) <= (1 if load > 0 else 0), "%s %s dan, yuk %d: xaritada %d kun, minib %d kun" % [road, town, load, days, log.days])
				_check(money - k.money >= log.days * k.feed(), "%s: yem hisoblanmadi" % road)
				_check(k.flags.get("yurgan_" + road, false), "%s: yo'l o'rganilmadi" % road)


## The chance the map shows and the chance of the ride, over many trips.
func _same_danger() -> void:
	for road: String in ["qum_yoli", "qizilqum", "shoh_yoli"]:
		var trips := 400
		var met := 0
		var said := 0.0
		for i in trips:
			var k := Karvon.new(world, i + 1)
			k.money = 100000
			k.skins = 5
			k.water = 8
			k.city = "buxoro"
			k.cargo.ipak = 12
			k.paid.ipak = 2000
			k.guards = 2
			k.news = []
			said += Road.preview(k, road).risk / 100.0
			met += int(_ride(k, road).attacks > 0)
		_check(absf(met - said) / trips < 0.055, "%s: xaritada %d%%, minib %d%%" % [road, said * 100 / trips, met * 100.0 / trips])


func _post() -> void:
	var k := Karvon.new(world, 3)
	k.money = 5000
	k.cargo.qogoz = 30
	var log := _ride(k, "shoh_yoli")
	_check(log.post == 1, "Dabusiya posti %d marta to'xtatdi" % log.post)
	_check(log.came == ["rustam_saroyi", "dabusiya", "qala_bog", "karmana", "raboti_malik", "gijduvon", "vobkent"], "Shoh yo'lidagi joylar: %s" % [log.came])
	# 300 metres to the side of the post the patrol sees one caravan in three
	var caught := 0
	for i in 200:
		k = Karvon.new(world, i)
		k.money = 5000
		k.cargo.qogoz = 30
		var seen := [0, 0]
		var trip := Journey.new(k, Clock.new())
		trip.post_dodged.connect(func(_id: String, by: bool) -> void:
			seen[0] += 1
			seen[1] += int(by))
		trip.leave(world.map.places.dabusiya.pos)
		for step in 90:
			trip.move(Vector2(1700 - step * 8, 650 - 300))
		_check(seen[0] == 1, "postni aylanib o'tish %d marta sanaldi" % seen[0])
		caught += seen[1]
	_check(absf(caught / 200.0 - 0.35) < 0.1, "patrul %d%% ushladi, qoida 35%%" % (caught / 2))


## A night in a rabot is quiet, and its well fills the skins.
func _shelter() -> void:
	for i in 300:
		var k := Karvon.new(world, i)
		k.city = "buxoro"
		k.cargo.ipak = 20
		k.money = 5000
		var clock := Clock.new()
		var trip := Journey.new(k, clock)
		var out := {}
		trip.day_over.connect(func(o: Dictionary) -> void: out.merge(o))
		trip.leave(world.map.places.raboti_malik.pos)
		k.water = 0.5
		trip.move(world.map.places.raboti_malik.pos + Vector2(40, 0))
		_check(k.water == k.water_room(), "quduqda suv to'lmadi")
		clock.step(Clock.LIGHT)
		_check(not out.is_empty() and not out.has("attack"), "rabotda hujum bo'ldi")


func _gates_and_lands() -> void:
	var k := Karvon.new(world, 1, true)
	var trip := Journey.new(k, Clock.new())
	var gate := []
	var shut := []
	trip.at_gate.connect(func(t: String) -> void: gate.append(t))
	trip.closed.connect(func(r: int) -> void: shut.append(r))
	var out := trip.leave(world.map.places.buxoro.pos)
	trip.move(out)
	trip.move(out + Vector2(-20, 0))
	_check(gate.is_empty(), "darvozadan chiqmay qaytib kirdi")
	trip.move(Vector2(1500, -50))
	trip.move(world.map.places.samarqand.pos + Vector2(-50, 0))
	_check(gate == ["samarqand"], "o'z shahriga qaytib kirolmadi: %s" % [gate])
	_check(trip.open_at(Vector2(500, 0)) and not trip.open_at(Vector2(-600, 300)), "2-hudud 1-bobda ochiq")
	trip.open_at(Vector2(-600, 300))
	_check(shut == [2], "yopiq yer haqida bir marta aytilsin: %s" % [shut])
	k.flags.region = 2
	_check(trip.open_at(Vector2(-600, 300)) and not trip.open_at(Vector2(-1500, 1900)), "3-hudud 2-bobda ochiq")
	# The watch tower opens the land around it
	k = Karvon.new(world, 1, true)
	trip = Journey.new(k, Clock.new())
	var found := []
	trip.found.connect(func(id: String) -> void: found.append(id))
	trip.leave(world.map.places.qorovul_tepa.pos)
	trip.move(world.map.places.qorovul_tepa.pos + Vector2(10, 0))
	_check("qorovul_tepa" in found and "dabusiya" in found and not "karmana" in found, "ko'rish nuqtasi: %s" % [found])


func _ferry() -> void:
	var ground := Ground.load_file()
	for road: String in ["daryo_yoli", "qizilqum", "ilonotti", "qamchiq_yoli"]:
		var k := Karvon.new(world, 2)
		k.flags.region = 3
		k.city = {"ilonotti": "samarqand", "qamchiq_yoli": "toshkent"}.get(road, "buxoro")
		k.money = 5000
		k.skins = 5
		k.water = 8
		var log := _ride(k, road)
		_check(log.ferry >= 1, "%s: kema chiqmadi" % road)
	for id: String in Journey.FERRIES:
		var trip := Journey.new(Karvon.new(world, 2), Clock.new())
		var line: PackedVector2Array = world.map.rivers[Journey.FERRIES[id]]
		var middle := Land.point(line, Land.nearest(line, world.map.places[id].pos).along)
		var side: Vector2 = middle.direction_to(world.map.places[id].pos)
		for s: float in [1.0, -1.0]:
			trip.pos = middle + side * s * 40.0
			var there := trip.other_bank(id, ground)
			_check((there - middle).dot(side) * s < 0.0 and there.distance_to(middle) < 70.0, "%s: kema noto'g'ri qirg'oqqa eltdi, %s" % [id, there - middle])
			_check(trip.other_bank(id, ground) != trip.pos and ground.height(there) > Ground.WATER, "%s: kema suvga tushirdi" % id)


func _saves() -> void:
	var before := FileAccess.get_file_as_bytes(Save.FILE) if Save.exists() else PackedByteArray()
	var k := Karvon.new(world, 9, true)
	Market.buy(k, "qogoz", 15)
	k.trip = {}
	_check(Save.write(k, {"place": Vector2(3, 4), "time": 50.0}), "saqlanmadi")
	var back := Save.read(world)
	_check(back.k.cargo.qogoz == 15 and back.k.money == k.money and back.extra.place == Vector2(3, 4), "saqlangan o'yin boshqacha")
	_check(var_to_str(back.k.to_save()) == var_to_str(k.to_save()), "saqlashda biror narsa yo'qoldi")
	Save.erase()
	_check(Save.read(world).is_empty(), "o'chirilmadi")
	if not before.is_empty():
		FileAccess.open(Save.FILE, FileAccess.WRITE).store_buffer(before)
