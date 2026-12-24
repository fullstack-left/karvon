class_name Journey
extends RefCounted
## Joins the free ride in 3D to the rules, which count in days. It watches where
## the caravan is and tells the game what that means; it draws nothing and asks
## nobody, so a test can ride a thousand trips without a screen.
##
## Every day, from dawn to dawn, the rules are asked exactly once: at dusk, or
## on the last stretch before a town. So a road costs the same number of days
## and the same danger as the map promised.

signal found(place: String) # first time on the map
signal came(place: String) # every time the caravan reaches it
signal at_gate(town: String)
signal day_over(out: Dictionary) # what Road.day_at said
signal post_near(place: String) # the toll post, on the road
signal post_dodged(place: String, seen: bool) # led round it through the sand
signal ferry_near(place: String)
signal sinks # the carts are in the sand now
signal closed(region: int) # a land of a later chapter

const GATE := 60.0 # metres from the middle of a town
const LEAVE := 78.0 # where the caravan starts outside it
const VIEW := 60.0 # from this close a watch place shows the land around
const VIEW_FAR := 500.0
const ROUND := 420.0 # so far from the post the patrol still rides
const LAST_STRETCH := 262.0 # just outside the safe ring of a town
const LOOK := 0.5 # metres between two looks round
const EDGE := 70.0 # so far ahead the storm at the end of the open land is seen
const FERRIES := {"amul": "amudaryo", "kechuv": "amudaryo", "chinoz": "sirdaryo", "oqjar": "sirdaryo"}

var k: Karvon
var map: Dictionary
var clock: Clock
var pos := Vector2.ZERO
var passed: Array = [] # places since the last evening
var asked := false # the rules, for this day
var pace := 1.0 # hunger and thirst of yesterday
var led := 0 # trips a guide has led since the game was opened
var wheels := 1.0 # how the land under them slows the carts
var near := {} # places the caravan is at now
var track := PackedVector2Array() # since dawn, one point every 20 metres
var at_edge := false # a land of a later chapter lies ahead
var _looked := Vector2.INF # where it looked round last
var _left := "" # the town it has just left
var _from := "" # and where the whole trip began
var _way := PackedVector2Array() # the whole trip, for the roads one knows
var _far_from := {} # towns it has been well away from: only those can be come to
var _round := false # the patrol was already rolled on this trip
var _ferry := ""
var _sunk := false # it was said on this trip why the carts are slow
var _closed := 0


func _init(karvon: Karvon, time: Clock) -> void:
	k = karvon
	map = k.world.map
	clock = time
	# Plain methods, not lambdas: those would keep this ride alive for ever
	clock.dusk.connect(_dusk)
	clock.dawn.connect(_morning)


## Out of the gate at dawn, towards `goal`.
func leave(goal: Vector2) -> Vector2:
	var home: Vector2 = map.places[k.city].pos
	_left = k.city
	_from = k.city
	Road.wander(k)
	k.trip.from = _from
	clock.time = 1.0
	asked = false
	passed = []
	near = {_left: true}
	_far_from = {}
	_round = false
	_sunk = false
	pace = 1.0
	wheels = 1.0
	pos = home + home.direction_to(goal) * LEAVE
	_looked = Vector2.INF
	track = PackedVector2Array([pos])
	_way = PackedVector2Array([pos])
	return pos


## Picks up a saved ride.
func resume(at: Vector2) -> void:
	pos = at
	_looked = Vector2.INF
	_from = k.trip.get("from", "")
	k.trip.erase("line") # saved while the map moved it: from here one rides
	track = PackedVector2Array([at])
	_way = PackedVector2Array([at])
	for id: String in map.places:
		if at.distance_to(map.places[id].pos) <= map.reach:
			near[id] = true


## Call in every frame of the ride. The places, the rivers and the lands are many;
## at a walk it is enough to look for them at every sixth picture.
func ride(to: Vector2, way: float) -> void:
	if to.distance_squared_to(_looked) < LOOK * LOOK:
		return
	_looked = to
	move(to)
	at_edge = Land.region(map, to + Vector2.from_angle(way) * EDGE) > int(k.flags.region)


## Call when the caravan has moved.
func move(to: Vector2) -> void:
	pos = to
	if track.is_empty() or track[-1].distance_to(pos) > 20.0:
		track.append(pos)
		_way.append(pos)
		var before := wheels
		wheels = Beasts.pace(k, Land.zone(map, pos))
		if wheels < before and wheels < 0.85 and not _sunk:
			_sunk = true
			sinks.emit()
	for id: String in map.places:
		_look(id, map.places[id], pos.distance_to(map.places[id].pos))
		if k.state != Karvon.State.ROAD:
			return
	_look_for_ferry()


## Metres per second in the saddle, as fast as the load and the thirst allow.
func speed() -> float:
	return Rider.WALK * Road.speed(k) / map.speed * pace * wheels


## May the caravan go there? The storm at the edge of the chapter says no.
func open_at(where: Vector2) -> bool:
	var region := Land.region(map, where)
	if region <= int(k.flags.region):
		_closed = 0
		return true
	if _closed != region:
		_closed = region
		closed.emit(region)
	return false


## Is there a wall round the fire tonight?
func sheltered() -> bool:
	return near.keys().any(func(id: String) -> bool:
		return "r" in map.places[id].type or "o" in map.places[id].type)


## Asks the rules about this day. Waits if something else is going on.
## `safe`: the night falls behind the walls of a rabot or in a village.
func evening(safe := false) -> void:
	if asked or k.state != Karvon.State.ROAD:
		return
	asked = true
	for id: String in near:
		if not id in passed and not "sh" in map.places[id].type:
			passed.append(id)
	var places := passed.filter(func(id: String) -> bool: return not "sh" in map.places[id].type)
	passed = []
	var out := Road.day_at(k, _middle(), places, safe)
	pace = out.pace
	day_over.emit(out)


## Time that a choice has cost (Road.delay) passes on the clock as well.
func lose_time() -> void:
	var metres: float = k.trip.get("hold", 0.0)
	if metres <= 0.0:
		return
	k.trip.hold = 0.0
	clock.step(minf(metres / map.speed, 1.0) * Clock.DAY)


## The guide goes on without the player: the rest of the way is counted by the
## rules alone. Today is counted from where the caravan stood at dawn, so
## nothing is won or lost by it. False if the road is out of sight.
func hand_over(road: String, from: String) -> bool:
	var near := Land.nearest(Land.path(map, road, from), pos)
	if near.far > 260.0 or k.state != Karvon.State.ROAD:
		return false
	Road.join(k, road, from, near.along, near.along + Road.speed(k) * (float(asked) - clock.time / Clock.DAY))
	return true


## The other bank, for the ferryman.
func other_bank(place: String, ground: Ground) -> Vector2:
	var line: PackedVector2Array = map.rivers[FERRIES[place]]
	var middle := Land.point(line, Land.nearest(line, pos).along)
	var way := pos.direction_to(middle)
	for i in 60:
		var there := middle + way * (10.0 + i * 2.0)
		if ground.height(there) > Ground.WATER + 0.8:
			return there
	return pos


## Roads the player has ridden himself may be travelled by the map later.
func knows(road: String) -> bool:
	return k.flags.get("yurgan_" + road, false)


# --- inside -----------------------------------------------------------------

func _look(id: String, place: Dictionary, far: float) -> void:
	var town: bool = "sh" in place.type
	if town and far > LAST_STRETCH + 60.0:
		_far_from[id] = true
	if town and _far_from.has(id) and not asked and far < LAST_STRETCH and int(place.region) <= int(k.flags.region) \
			and clock.time > 6.0 and _walked() > 30.0:
		evening()
		if k.state != Karvon.State.ROAD:
			return
	if id == _left:
		if far > LEAVE + 40.0:
			_left = ""
	elif town and far < GATE:
		if int(place.region) <= int(k.flags.region):
			_learn_road(id)
			near = {}
			at_gate.emit(id)
		return
	if far <= map.reach and not near.has(id):
		near[id] = true
		if not town:
			_come(id, place)
	elif far > map.reach + 25.0:
		near.erase(id)
	if "k" in place.type and far < VIEW and not k.flags.get("korgan_" + id):
		k.flags["korgan_" + id] = true
		for other: String in map.places:
			if place.pos.distance_to(map.places[other].pos) <= VIEW_FAR and int(map.places[other].region) <= int(k.flags.region):
				_mark(other)
	if _is_post(id) and not _round and far > map.reach and far < ROUND and Deals.toll(k) > 0 \
			and _goes_by(place.pos):
		_round = true
		post_dodged.emit(id, not Deals.slip_past(k))


func _come(id: String, place: Dictionary) -> void:
	if int(place.region) > int(k.flags.region):
		return
	_mark(id)
	Road.find(k, id) # its well is open at once, not only in the evening
	if not id in passed:
		passed.append(id)
	if _is_post(id):
		_round = true
		if Deals.toll(k) > 0:
			post_near.emit(id)
	came.emit(id)


func _mark(id: String) -> void:
	if not k.places.has(id):
		k.places[id] = true
		found.emit(id)


func _is_post(id: String) -> bool:
	return map.roads.values().any(func(r: Dictionary) -> bool: return r.get("post") == id)


## Abreast of the post, not merely somewhere in its land.
func _goes_by(post: Vector2) -> bool:
	if track.size() < 2:
		return false
	var way := track[-1] - track[-2]
	return absf(way.normalized().dot((post - pos).normalized())) < 0.25


func _look_for_ferry() -> void:
	var now := ""
	for id: String in FERRIES:
		if pos.distance_to(map.places[id].pos) < 190.0 and Land.nearest(map.rivers[FERRIES[id]], pos).far < 48.0:
			now = id
	if now != "" and now != _ferry and int(map.places[now].region) <= int(k.flags.region):
		ferry_near.emit(now)
	_ferry = now


func _dusk(_day: int) -> void:
	evening(sheltered())


func _morning(_day: int) -> void:
	asked = false
	track = PackedVector2Array([pos])


func _walked() -> float:
	return Land.length(track)


## The rules go by the land in the middle of a day's way, not of its last step.
func _middle() -> Vector2:
	var half := speed() * Clock.DAY / 2.0 - LEAVE # the map counts from the middle of the town
	return Land.point(track, half) if track.size() > 1 and _walked() > half else pos


func _learn_road(town: String) -> void:
	for road: String in map.roads:
		var ends: Array = map.roads[road].ends
		if not (town in ends and _from in ends) or town == _from:
			continue
		var close := 0
		for p in _way:
			close += int(Land.nearest(map.roads[road].line, p).far < 220.0)
		if close > _way.size() * 0.6:
			k.flags["yurgan_" + road] = true
