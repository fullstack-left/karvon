class_name Ledger
extends RefCounted
## The book of the house. At every gate the leader counts what everything is
## worth: money, goods at what they cost, animals, skins, and what has already
## been paid for the debt and for the father's inn. Two lines of the book next
## to each other are one trip, and the difference is what it has brought.

const KEEP := 60 # lines, then the oldest are torn out
const PARTS := {"hovli": "S1", "tuyaxona": "S2", "saroy": "2.9"} # flag -> the quest that names the price


static func worth(k: Karvon) -> int:
	var sum := k.money + k.camels * int(k.world.camel.price) + k.skins * int(k.world.water.skin_price)
	for good: String in k.paid:
		sum += int(k.paid[good])
	for kind: String in k.beasts:
		sum += int(k.beasts[kind]) * int(k.world.beasts[kind].price)
	sum -= int(k.credit.get("sum", 0))
	if k.flags.has("qarz"):
		sum += 2000 - int(k.flags.qarz)
	for flag: String in PARTS:
		if k.flags.get(flag):
			sum += int(k.world.story.quests[PARTS[flag]].need.money)
	return sum + Estate.worth(k) + Second.worth(k) + Fort.worth(k)


## The caravan rides out of this town.
static func note(k: Karvon) -> void:
	k.ledger.append({"day": k.day, "city": k.city, "worth": worth(k)})
	while k.ledger.size() > KEEP:
		k.ledger.pop_front()


## Every trip so far, the last one first: {from, to, days, gain}. A trip ends
## when the caravan leaves the next town, so that what was sold there counts.
static func trips(k: Karvon) -> Array:
	var out := []
	for i in range(1, k.ledger.size()):
		var a: Dictionary = k.ledger[i - 1]
		var b: Dictionary = k.ledger[i]
		out.push_front({"from": a.city, "to": b.city, "days": b.day - a.day, "gain": b.worth - a.worth})
	return out
