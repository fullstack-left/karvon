class_name Road
extends RefCounted
## Days on the way: feed, wages, water, weather, danger, arrival. The 3D world
## calls the same functions when its sun goes down.

const SLACK := 30.0 # metres: this close counts as arrived


## Roads that leave this town and that the story has opened.
static func options(k: Karvon) -> Array[String]:
	var list: Array[String] = []
	var towns := k.open_cities()
	for road: String in k.world.map.roads:
		var ends: Array = k.world.map.roads[road].ends
		if k.city in ends and ends[0] in towns and ends[1] in towns:
			list.append(road)
	return list


static func other_end(k: Karvon, road: String) -> String:
	var ends: Array = k.world.map.roads[road].ends
	return ends[1] if ends[0] == k.city else ends[0]


## The other end than `town`, wherever the caravan is.
static func other_end_of(map: Dictionary, road: String, town: String) -> String:
	var ends: Array = map.roads[road].ends
	return ends[1] if ends[0] == town else ends[0]


## Metres a day: heavy camels are slow, up to 30% when quite full.
static func speed(k: Karvon) -> float:
	var slow: float = k.world.slow_when_full - k.world.skills.tungi_yurish.slow * k.skills.tungi_yurish
	return k.world.map.speed / (1.0 + maxf(0.0, slow) * maxf(0.0, k.fullness() - 0.5) * 2.0)


## What the player sees before choosing a road. `thirst` is the number of days
## the water will not reach, `risk` the chance in percent of being attacked.
static func preview(k: Karvon, road: String, through: Array = []) -> Dictionary:
	var map: Dictionary = k.world.map
	var line := Land.path(map, road, k.city, through)
	var length := Land.length(line)
	var stops := Land.stops(map, line)
	var step := speed(k)
	var gone := -_longer(k, road)
	var water := k.water_room()
	var out := {"to": other_end(k, road), "days": 0, "thirst": 0, "places": []}
	var safe := 1.0
	while gone < length - SLACK:
		var zone := Land.zone(map, Land.point(line, clampf(gone + step / 2.0, 0.0, length)))
		var today := step * Beasts.pace(k, zone)
		out.days += 1
		if zone.get("dry", false):
			out.thirst += int(water < 1.0)
			water = maxf(0.0, water - Beasts.thirst(k))
		for s: Dictionary in stops:
			if s.along > gone and s.along <= gone + today:
				water = minf(k.water_room(), water + map.wells.get(s.place, 0.0))
				out.places.append(s.place)
		safe *= 1.0 - day_risk(k, zone)
		gone += today
	out.risk = roundi((1.0 - safe) * 100.0)
	out.cost = out.days * (k.feed() + k.wages()) + int(map.roads[road].get("fee", 0))
	out.toll = Deals.toll(k, road) if map.roads[road].has("post") else 0
	return out


## Leaves town. `through` are places away from the road to call at; `around`
## means slipping past the toll post.
static func depart(k: Karvon, road: String, through: Array = [], around := false) -> bool:
	if k.state != Karvon.State.TOWN or not road in options(k):
		return false
	var map: Dictionary = k.world.map
	var line := Land.path(map, road, k.city, through)
	_leave(k, {
		"road": road, "to": other_end(k, road), "line": line, "length": Land.length(line),
		"stops": Land.stops(map, line), "gone": 0.0, "hold": _longer(k, road), "days": 0, "around": around,
	})
	return true


## A caravan that is already under way goes on by the rules alone, as after
## depart(). `along` is where it is, `gone` where it would be by whole days.
static func join(k: Karvon, road: String, from: String, along: float, gone: float) -> void:
	var line := Land.path(k.world.map, road, from)
	var ends: Array = k.world.map.roads[road].ends
	k.trip.merge({
		"road": road, "to": ends[1] if ends[0] == from else ends[0], "line": line, "length": Land.length(line),
		"stops": Land.stops(k.world.map, line).filter(func(s: Dictionary) -> bool: return s.along > along),
		"gone": maxf(gone, 0.0), "around": false,
	}, true)


## One day on the way. Returns what happened: {zone, places, attack, event,
## arrived}. An attack or an event waits for the player before the next day.
static func next_day(k: Karvon) -> Dictionary:
	var t := k.trip
	if t.gone >= t.length - SLACK:
		return _arrive(k, {"places": []})
	var step := speed(k)
	var zone := _step_into(k, Land.point(t.line, minf(t.gone + step / 2.0, t.length)))
	step *= _spend(k, zone) * Beasts.pace(k, zone)
	k.pass_day()
	t.days += 1
	var held := minf(step, t.hold)
	t.hold -= held
	step -= held
	var out := {"zone": zone.id, "places": _pass_places(k, t.gone, t.gone + step)}
	t.gone += step
	if _something_happens(k, zone, out):
		return out
	return _arrive(k, out) if t.gone >= t.length - SLACK else out


## One day anywhere on the open map, for a caravan that leaves the roads. The
## 3D world moves it and tells which places it passed; `pace` in the answer
## says how much slower hunger and thirst make it tomorrow; what the land does
## to wheels the ride asks Beasts.pace for itself. `safe` is a night
## behind the walls of a rabot or in a village: nobody attacks there.
static func day_at(k: Karvon, pos: Vector2, passed: Array, safe := false) -> Dictionary:
	if Outlaw.on(k):
		return Outlaw.day_at(k, pos, passed)
	var zone := _step_into(k, pos)
	var why := []
	var out := {"zone": zone.id, "places": passed, "pace": _spend(k, zone, why), "slow": why}
	k.pass_day()
	for place: String in passed:
		find(k, place)
	if not safe:
		_something_happens(k, zone, out)
	return out


## The caravan comes to a place: it is on the map now, and its well is open.
static func find(k: Karvon, place: String) -> void:
	k.places[place] = true
	k.water = minf(k.water_room(), k.water + _well(k, place))


## Walks out of town without choosing a road.
static func wander(k: Karvon) -> void:
	_leave(k, {"road": "", "hold": 0.0, "days": 0})


## Walks into a town, by whatever way.
static func enter(k: Karvon, town: String) -> void:
	k.trip.to = town
	_arrive(k, {})


## A day in one place on the way: the camels eat and drink all the same.
static func wait_day(k: Karvon) -> void:
	if k.trip.has("pos"):
		_spend(k, Land.zone(k.world.map, k.trip.pos))
	k.pass_day()


## Costs `metres` of the way without getting further.
static func delay(k: Karvon, metres: float) -> void:
	if not k.trip.is_empty():
		k.trip.hold += metres


## Chance in percent of being attacked on a whole crossing. Nobody bothers
## about empty camels, rich cargo draws bandits, guards keep them off. All of
## it levels out, so late in the game the road never gets hopeless.
static func risk(k: Karvon, danger: float, heat: float, guards: int) -> float:
	var r: Dictionary = k.world.risk
	var greed: float = r.greed[0] + r.greed[1] * heat / (heat + r.rich_cargo)
	var cover: float = r.guards_max_cut * guards / (guards + r.guards_half)
	var scout: float = 1.0 - k.world.skills.iztoparlik.risk * k.skills.iztoparlik
	return clampf(danger * greed * (1.0 - cover) * scout * Beasts.scouting(k), r.min, r.max)


static func danger(k: Karvon, zone: Dictionary) -> float:
	var d: float = zone.danger
	if d <= 0.0:
		return 0.0
	for n: Dictionary in k.news:
		if n.get("zone") == zone.id:
			d += k.world.news_list[n.id].danger
	if zone.id == "qizilqum" and k.flags.get("sardoba"):
		d -= 7.0 # quest Y7: people travel by the mended cistern again
	if (zone.id in ["shoh", "daryo"] and k.rank("hokim") >= 3) or (zone.id == "qarnob" and k.rank("qaroqchi") >= 3):
		d *= k.world.rep.patrol
	if zone.get("dry", false) and k.rank("kochmanchi") >= 3:
		d *= k.world.rep.nomad_quiet
	return maxf(1.0, d)


## The same for one day, so that a crossing of the usual length adds up to it.
static func day_risk(k: Karvon, zone: Dictionary) -> float:
	if zone.danger <= 0:
		return 0.0
	return 1.0 - pow(1.0 - risk(k, danger(k, zone), k.cargo_heat(), k.guards) / 100.0, 1.0 / zone.days)


# --- inside -----------------------------------------------------------------

static func _leave(k: Karvon, trip: Dictionary) -> void:
	if k.flags.get("sotdi"):
		k.bonus.erase("sell")
	Ledger.note(k)
	k.today = {}
	k.haggle = {}
	k.trip = trip
	k.state = Karvon.State.ROAD


## Remembers where the caravan is and how often it came into each land: some
## people wait there for its second visit.
static func _step_into(k: Karvon, pos: Vector2) -> Dictionary:
	var zone := Land.zone(k.world.map, pos)
	if k.trip.get("zone") != zone.id:
		k.trip.zone = zone.id
		k.flags["kirdi_" + zone.id] = k.flags.get("kirdi_" + zone.id, 0) + 1
	k.trip.pos = pos
	return zone


## An attack or an event, never both on one day. True if the player has to act.
static func _something_happens(k: Karvon, zone: Dictionary, out: Dictionary) -> bool:
	if _attacked(k, zone, out.places):
		out.attack = true
		return true
	var event := Events.roll(k, zone)
	if event != "":
		Events.begin(k, event)
		out.event = event
	return event != ""


## Feed, wages and water of one day. Returns how much of a day's way the
## caravan still manages: less when hungry or thirsty.
static func _spend(k: Karvon, zone: Dictionary, why := []) -> float:
	var pace := 1.0
	while k.wages() > 0 and k.money < k.feed() + k.wages():
		k.guards -= 1 # unpaid men walk off
	if k.money < k.feed():
		pace *= 0.7
		why.append("och")
	k.money = maxi(0, k.money - k.feed() - k.wages())
	if zone.get("dry", false):
		if k.water < 1.0:
			pace *= k.world.water.thirst_speed
			why.append("chanqoq")
			k.guards = maxi(0, k.guards - 1)
		k.water = maxf(0.0, k.water - Beasts.thirst(k))
	return pace


static func _pass_places(k: Karvon, from: float, to: float) -> Array:
	var map: Dictionary = k.world.map
	var road: Dictionary = map.roads[k.trip.road]
	var list := []
	for s: Dictionary in k.trip.stops:
		if s.along <= from or s.along > to:
			continue
		find(k, s.place)
		if s.place == road.get("post"):
			Effects.pay(k, int(road.get("fee", 0)))
			if k.trip.around:
				Deals.slip_past(k)
			else:
				Deals.pay_toll(k, k.trip.road)
		list.append(s.place)
	return list


static func _well(k: Karvon, place: String) -> float:
	if place == "eski_sardoba" and k.flags.get("sardoba"):
		return 9.0
	if "o" in k.world.map.places[place].type and k.rank("kochmanchi") <= -2:
		return 0.0 # a camp gives nothing to people it does not trust
	return k.world.map.wells.get(place, 0.0)


static func _attacked(k: Karvon, zone: Dictionary, passed: Array) -> bool:
	var boss := Story.boss(k, zone.id, passed)
	if boss != "":
		Bandits.meet(k, int(k.world.story.bosses[boss].size), boss)
		return true
	var waiting := Board.ambush(k)
	if waiting > 0:
		Bandits.meet(k, waiting)
		return true
	if Scout.settled(k): # he has seen for himself what waits there
		if int(k.trip.lurk) > 0:
			Bandits.meet(k, int(k.trip.lurk))
		return int(k.trip.lurk) > 0
	if k.day < k.calm_until or k.rng.randf() >= day_risk(k, zone):
		return false
	Bandits.meet(k, k.rng.randi_range(int(zone.gang[0]), int(zone.gang[1])))
	return true


static func _arrive(k: Karvon, out: Dictionary) -> Dictionary:
	k.city = k.trip.to
	k.trip = {}
	k.guide = {}
	k.state = Karvon.State.TOWN
	k.log.trips += 1
	Market.arrive(k)
	Story.reached(k, k.city)
	Board.settle(k)
	Board.arrive(k)
	out.arrived = true
	return out


## News can make a road longer: the river is high, the ferries are slow.
static func _longer(k: Karvon, road: String) -> float:
	var more := 0.0
	for n: Dictionary in k.news:
		if n.get("road") == road:
			more += k.world.news_list[n.id].get("longer", 0.0)
	return more
