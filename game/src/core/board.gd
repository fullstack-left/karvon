class_name Board
extends RefCounted
## The board of errands by the gate, from the title of karvonboshi on: dens to
## raid, guests to bring, lost caravans, treasure, letters and big orders.
## Numbers and words: data/taxta.json. k.board: town -> {until, list};
## k.jobs: what the player has taken.
##
## A job: {id, kind, from, until, pay, done} and by kind: `to` a town, `road`,
## `spots` places in the open land, `right` the one of them that counts,
## `seen` those looked at, `size` of a gang, `good`, `units`, `price`, `a`, `b`
## two landmarks, `cost`, `guest`, `ridden` his days on the road, `rest` until this day the den is awake.

const TOWN_FAR := 230.0 # nothing hides closer to a town
const RIVER_FAR := 130.0
const PLACE_FAR := 90.0


static func book(k: Karvon) -> Dictionary:
	return k.world.taxta


static func spec(k: Karvon, job: Dictionary) -> Dictionary:
	return book(k).kinds[job.kind]


# --- what hangs there -------------------------------------------------------

static func offers(k: Karvon) -> Array:
	return k.board.get(k.city, {}).get("list", []) if k.state == Karvon.State.TOWN else []


## Every town changes its board after some days, whoever is looking.
static func arrive(k: Karvon) -> void:
	if k.title < int(book(k).from_title) or k.day <= int(k.board.get(k.city, {}).get("until", 0)):
		return
	var list := []
	var kinds: Array = book(k).kinds.keys().filter(func(kind: String) -> bool: return not kind in ["qaytar", "talon"])
	var n := k.rng.randi_range(int(book(k).count[0]), int(book(k).count[1]))
	while list.size() < n and not kinds.is_empty():
		var kind: String = kinds.pop_at(k.rng.randi() % kinds.size())
		var job := _make(k, kind)
		if not job.is_empty():
			list.append(job)
	k.board[k.city] = {"until": k.day + k.rng.randi_range(int(book(k).stay[0]), int(book(k).stay[1])), "list": list}


static func _make(k: Karvon, kind: String) -> Dictionary:
	var s: Dictionary = book(k).kinds[kind]
	var level := clampi(k.title, 1, book(k).pay.size() - 1)
	var roads := Road.options(k)
	if roads.is_empty():
		return {}
	k.flags.taxta = int(k.flags.get("taxta", 0)) + 1
	var job := {"id": k.flags.taxta, "kind": kind, "from": k.city, "days": int(s.days), "done": false,
			"pay": roundi(book(k).pay[level] * s.pay * k.rng.randf_range(0.9, 1.15) / 10.0) * 10}
	var road: String = roads[k.rng.randi() % roads.size()]
	job.to = Road.other_end(k, road)
	job.road = road
	match kind:
		"ov":
			job.size = roundi(book(k).gang[level] * k.rng.randf_range(0.85, 1.15))
			job.spots = _hidden(k, road, 1)
		"kuzatuv":
			job.guest = k.rng.randi() % s.guests.size()
			job.size = roundi(book(k).gang[level] * k.rng.randf_range(0.75, 1.0))
		"qidiruv":
			job.spots = _hidden(k, road, 3)
			job.right = k.rng.randi() % 3
			job.seen = []
		"xazina":
			var pair := _landmarks(k)
			if pair.is_empty():
				return {}
			job.a = pair[0]
			job.b = pair[1]
			job.spots = [pair[2]]
			job.cost = roundi(job.pay * s.cost / 5.0) * 5
			job.trap = k.rng.randf() < 0.35
			job.size = roundi(book(k).gang[level] * 0.7)
		"xat":
			job.days = ceili((k.world.map.roads[road].length - Road.SLACK) / k.world.map.speed) + 1
			job.pay = roundi(job.pay * (0.5 + 0.12 * job.days) / 10.0) * 10
		"buyurtma":
			var goods: Array = k.open_goods().filter(func(g: String) -> bool: return k.world.cities[k.city][g] >= 1.0)
			job.good = goods[k.rng.randi() % goods.size()]
			job.to = k.city
			job.price = roundi(Market.usual(k.world, k.city, job.good) * (1.0 + s.over))
			job.units = maxi(8, roundi(book(k).bulk[level] * 30.0 / (30.0 + k.world.goods[job.good].price) * 1.6))
	return {} if job.has("spots") and job.spots.is_empty() else job


## Places beside a road where one sees nothing from it.
static func _hidden(k: Karvon, road: String, count: int) -> Array:
	var map: Dictionary = k.world.map
	var line: PackedVector2Array = map.roads[road].line
	var length := Land.length(line)
	var list := []
	for i in 160:
		if list.size() == count:
			break
		var gone := k.rng.randf_range(0.2, 0.8) * length
		var ahead := (Land.point(line, gone + 5.0) - Land.point(line, gone)).normalized()
		var pos := Land.point(line, gone) + ahead.orthogonal() * k.rng.randf_range(120.0, 260.0) * (1.0 if k.rng.randf() < 0.5 else -1.0)
		if open_land(k, pos) and list.all(func(p: Vector2) -> bool: return p.distance_to(pos) > 220.0):
			list.append(pos)
	return list if list.size() == count else []


## Open land of an opened chapter, away from walls, wells and water.
static func open_land(k: Karvon, pos: Vector2) -> bool:
	var map: Dictionary = k.world.map
	if Land.region(map, pos) > int(k.flags.region):
		return false
	for id: String in map.places:
		if pos.distance_to(map.places[id].pos) < (TOWN_FAR if "sh" in map.places[id].type else PLACE_FAR):
			return false
	for r: String in map.rivers:
		if Land.nearest(map.rivers[r], pos).far < RIVER_FAR:
			return false
	for r: String in map.roads:
		if Land.nearest(map.roads[r].line, pos).far < 60.0:
			return false
	return true


## Two known places and the free land half way between them.
static func _landmarks(k: Karvon) -> Array:
	var map: Dictionary = k.world.map
	var known: Array = map.places.keys().filter(func(id: String) -> bool:
		return k.places.has(id) and not "f" in map.places[id].type and int(map.places[id].region) <= int(k.flags.region))
	var pairs := []
	for i in known.size():
		for j in range(i + 1, known.size()):
			var a: Vector2 = map.places[known[i]].pos
			var b: Vector2 = map.places[known[j]].pos
			if a.distance_to(b) > 420.0 and a.distance_to(b) < 1100.0 and open_land(k, (a + b) / 2.0):
				pairs.append([known[i], known[j], (a + b) / 2.0])
	return pairs[k.rng.randi() % pairs.size()] if not pairs.is_empty() else []


# --- taking and giving up ---------------------------------------------------

static func may_take(k: Karvon, job: Dictionary) -> bool:
	return k.jobs.filter(func(j: Dictionary) -> bool: return j.kind != "qaytar").size() < int(book(k).most) and k.money >= int(job.get("cost", 0)) and job in offers(k)


static func take(k: Karvon, job: Dictionary) -> bool:
	if not may_take(k, job):
		return false
	k.money -= int(job.get("cost", 0))
	k.board[k.city].list.erase(job)
	job.until = k.day + int(job.days)
	k.jobs.append(job)
	return true


## The word is broken: what is taken and not done costs a little of the name.
static func give_up(k: Karvon, job: Dictionary) -> void:
	k.jobs.erase(job)
	if not job.done and job.kind != "xazina":
		for group: String in spec(k, job).rep:
			k.add_rep(group, -0.5)


## The second caravan was robbed between these towns: whoever finds the den
## gets back what was taken. It comes by itself and takes no place on the list.
static func robbed(k: Karvon, a: String, b: String, lost: int) -> void:
	var road := ""
	for r: String in k.world.map.roads:
		if a in k.world.map.roads[r].ends and b in k.world.map.roads[r].ends:
			road = r
	var spots := _hidden(k, road, 1)
	if spots.is_empty():
		return
	k.flags.taxta = int(k.flags.get("taxta", 0)) + 1
	var level := clampi(k.title, 1, book(k).gang.size() - 1)
	k.jobs.append({"id": k.flags.taxta, "kind": "qaytar", "from": a, "to": b, "road": road, "days": 15, "until": k.day + 15, "done": false,
			"pay": lost, "size": int(book(k).gang[level]), "spots": spots})


# --- in the open land -------------------------------------------------------

## Places of jobs that are still to be found: [[job, number, pos]].
static func spots(k: Karvon) -> Array:
	var list := []
	for job: Dictionary in k.jobs:
		if job.done:
			continue
		for i in job.get("spots", []).size():
			if not i in job.get("seen", []):
				list.append([job, i, job.spots[i]])
	return list


## The job whose place the caravan has reached, or [].
static func here(k: Karvon, pos: Vector2) -> Array:
	for s: Array in spots(k):
		if s[2].distance_to(pos) < book(k).reach and int(s[0].get("rest", 0)) <= k.day:
			return s
	return []


## An ambush for the guest: once, on his second day on the road.
static func ambush(k: Karvon) -> int:
	for job: Dictionary in k.jobs:
		if job.kind == "kuzatuv" and int(job.get("ridden", 0)) < 2:
			job.ridden = int(job.get("ridden", 0)) + 1
			if job.ridden == 2:
				return int(job.size)
	return 0


## A battle on the road is lost: the guest goes with the bandits.
static func beaten(k: Karvon) -> void:
	for job: Dictionary in k.jobs.duplicate():
		if job.kind == "kuzatuv":
			give_up(k, job)
			k.jobs_over.append([job, false])


static func raided(k: Karvon, job: Dictionary, won: bool) -> void:
	job.done = won
	if not won:
		job.rest = k.day + 1


## What was found is one's own at once. `share`: of the promised money.
static func found(k: Karvon, job: Dictionary, share := 1.0) -> void:
	k.money += roundi(job.pay * share)
	job.done = true
	k.jobs.erase(job)
	_thank(k, job)


# --- in town ----------------------------------------------------------------

## Hands over goods for a big order. Returns units.
static func deliver(k: Karvon, job: Dictionary) -> int:
	if job.kind != "buyurtma" or k.city != job.to or k.state != Karvon.State.TOWN:
		return 0
	var n := mini(int(job.units), k.cargo[job.good])
	if n < 1:
		return 0
	var cost := Market.cost_of(k, job.good, n)
	k.money += n * int(job.price)
	k.xp += maxi(0, n * int(job.price) - cost)
	k.cargo[job.good] -= n
	k.paid[job.good] -= cost
	job.units -= n
	if job.units < 1:
		job.done = true
	return n


## Jobs that are paid at this gate. They leave the list with it.
static func settle(k: Karvon) -> void:
	for job: Dictionary in k.jobs.duplicate():
		if job.done or (job.kind in ["kuzatuv", "xat"] and k.city == job.to and k.day <= job.until):
			job.done = true
			k.jobs.erase(job)
			k.money += int(job.pay)
			_thank(k, job)
			k.jobs_over.append([job, true])


static func _thank(k: Karvon, job: Dictionary) -> void:
	k.log.gifts += int(job.pay)
	k.flags.taxta_ok = int(k.flags.get("taxta_ok", 0)) + 1
	for group: String in spec(k, job).rep:
		k.add_rep(group, float(spec(k, job).rep[group]) * 0.5)


static func pass_day(k: Karvon) -> void:
	for job: Dictionary in k.jobs.duplicate():
		if not job.done and k.day > int(job.until):
			give_up(k, job)
			k.jobs_over.append([job, false])


# --- words ------------------------------------------------------------------

## What the slots of the texts stand for.
static func slots(k: Karvon, job: Dictionary) -> Dictionary:
	var name := func(id: String) -> String: return k.world.map.places[id].name if id != "" else ""
	return {
		"n": int(job.get("units", job.get("size", 0))), "shahar": name.call(job.to), "kun": int(job.days),
		"a": name.call(job.get("a", "")), "b": name.call(job.get("b", "")), "narx": int(job.get("price", 0)),
		"mol": k.world.goods[job.good].name.to_lower() if job.has("good") else "",
	}


static func text(k: Karvon, job: Dictionary) -> String:
	var s := spec(k, job)
	return s.guests[job.guest].text if job.has("guest") else s.text
