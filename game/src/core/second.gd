class_name Second
extends RefCounted
## A second caravan that goes by itself between two inns of one's own, with a
## leader one has chosen and the money one has put in. It brings a share of it
## home after every round; now and then it is robbed, and then somebody has to
## ride and get the goods back (an errand, see Board). Numbers: data/mulk.json.
##   k.second  {who, a, b, stake, purse, until, days, rounds, robbed}


static func book(k: Karvon) -> Dictionary:
	return k.world.mulk.second


static func on(k: Karvon) -> bool:
	return not k.second.is_empty()


## Towns with an inn of one's own that a road joins to this one.
static func ends(k: Karvon) -> Array:
	var list := []
	for road: String in Road.options(k):
		var there := Road.other_end(k, road)
		if Estate.inn_level(k, there) > 0 and not there in list:
			list.append(there)
	return list


## Days for the way there and back.
static func days(k: Karvon, a: String, b: String) -> int:
	var best := INF
	for road: String in k.world.map.roads:
		var ends_: Array = k.world.map.roads[road].ends
		if a in ends_ and b in ends_:
			best = minf(best, k.world.map.roads[road].length)
	return 2 * ceili(best / float(k.world.map.speed)) + 1


static func may_start(k: Karvon, there: String, stake: int) -> bool:
	return not on(k) and k.title >= int(book(k).title) and k.state == Karvon.State.TOWN and Estate.inn_level(k, k.city) > 0 \
			and there in ends(k) and k.money >= stake


static func start(k: Karvon, who: String, there: String, stake: int) -> bool:
	if not may_start(k, there, stake):
		return false
	k.money -= stake
	var way := days(k, k.city, there)
	k.second = {"who": who, "a": k.city, "b": there, "stake": stake, "purse": 0, "days": way, "until": k.day + way, "rounds": 0, "robbed": 0}
	return true


static func here(k: Karvon) -> bool:
	return on(k) and k.state == Karvon.State.TOWN and k.city in [k.second.a, k.second.b]


## What it has earned, at either end of its way.
static func take(k: Karvon) -> int:
	if not here(k):
		return 0
	var sum := int(k.second.purse)
	k.second.purse = 0
	k.money += sum
	return sum


## Sends the men home: the stake and what it has earned come back.
static func stop(k: Karvon) -> int:
	if not here(k):
		return 0
	var sum := int(k.second.stake) + int(k.second.purse)
	k.second = {}
	k.money += sum
	return sum


static func pass_day(k: Karvon) -> void:
	if not on(k) or k.day < int(k.second.until):
		return
	var s := k.second
	var leader: Dictionary = book(k).leaders[s.who]
	s.until = k.day + int(s.days)
	s.rounds += 1
	if k.rng.randf() >= float(leader.risk):
		s.purse += roundi(s.stake * float(leader.gain) * k.rng.randf_range(0.6, 1.4))
		return
	var lost := roundi(s.stake * float(book(k).lost))
	s.stake -= lost
	s.robbed += 1
	Board.robbed(k, s.a, s.b, lost)


static func worth(k: Karvon) -> int:
	return int(k.second.stake) + int(k.second.purse) if on(k) else 0
