class_name Scout
extends RefCounted
## A ride ahead on a fast horse, once a day while the sun is up. What waits for
## the caravan tonight is thrown now and not in the evening, so the odds stay
## the same; only the player knows them. Knowing is worth a lot: he may fall
## upon them, go round them for certain or be ready.
##   k.trip.scouted  the day he looked
##   k.trip.lurk     men who wait there, 0: nobody


static func may(k: Karvon) -> bool:
	return k.state == Karvon.State.ROAD and int(k.beasts.ot) > 0 and k.trip.get("scouted", -1) != k.day \
			and k.trip.get("scouted_at", -1) != k.day


## Throws what the evening would have thrown. Chiefs and the men of an errand
## keep to their own hour.
static func look(k: Karvon, pos: Vector2) -> int:
	var zone := Land.zone(k.world.map, pos)
	k.trip.scouted = k.day
	k.trip.lurk = 0
	if k.day >= k.calm_until and k.rng.randf() < Road.day_risk(k, zone):
		k.trip.lurk = k.rng.randi_range(int(zone.gang[0]), int(zone.gang[1]))
	return k.trip.lurk


## Has the evening of this day been settled by a scout? (the day has just turned)
static func settled(k: Karvon) -> bool:
	return k.trip.get("scouted", -1) == k.day - 1


## Round them, with time lost but nothing risked.
static func go_round(k: Karvon) -> void:
	Road.delay(k, k.world.bandits.dodge_days * k.world.map.speed)
	k.trip.lurk = 0
	k.xp += 30


## They are met on the caravan's terms: the ranks closed, or asleep by their fire.
static func meet(k: Karvon, surprise: bool) -> void:
	var size := int(k.trip.lurk)
	k.trip.lurk = 0
	Bandits.meet(k, size)
	Bandits.brace(k)
	if surprise:
		k.gang.size = maxi(2, roundi(k.gang.size * (1.0 - float(k.world.bandits.surprise))))
		k.gang.surprise = true
