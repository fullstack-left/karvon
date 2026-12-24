class_name Beasts
extends RefCounted
## Animals beside the camels, and the guide. Each is good at one thing and
## costs something else (data/world.json, "beasts" and "guide"):
##   eshak  cheap, carries little, drinks in the desert
##   ot     carries nothing, but riders see trouble earlier and get away
##   arava  carries as much as two camels and a half, crawls through sand
## The camel stays the only one that is never wrong.

const KINDS: Array[String] = ["eshak", "ot", "arava"]


static func none() -> Dictionary:
	return {"eshak": 0, "ot": 0, "arava": 0}


static func spec(k: Karvon, kind: String) -> Dictionary:
	return k.world.beasts[kind]


# --- what they do -----------------------------------------------------------

static func carries(k: Karvon) -> int:
	var sum := 0
	for kind in KINDS:
		sum += k.beasts[kind] * int(spec(k, kind).carries)
	return sum


static func feed(k: Karvon) -> float:
	var sum := 0.0
	for kind in KINDS:
		sum += k.beasts[kind] * spec(k, kind).feed
	return sum


## Water of one day in the desert, 1.0 for camels alone.
static func thirst(k: Karvon) -> float:
	var sum := 1.0
	for kind in KINDS:
		sum += k.beasts[kind] * spec(k, kind).dry
	return sum


## How much of a day's way is left in this land: wheels sink in sand.
static func pace(k: Karvon, zone: Dictionary) -> float:
	return float(zone.get("wheels", 1.0)) if k.beasts.arava > 0 else 1.0


## Riders ahead of the caravan and a man who knows the way keep trouble off.
static func scouting(k: Karvon) -> float:
	var sum: float = 1.0 - spec(k, "ot").scout * k.beasts.ot
	return sum * (1.0 - k.world.guide.scout if has_guide(k) else 1.0)


static func escape(k: Karvon) -> float:
	return spec(k, "ot").escape * k.beasts.ot


# --- buying and selling -----------------------------------------------------

static func may_buy(k: Karvon, kind: String) -> bool:
	return k.state == Karvon.State.TOWN and k.beasts[kind] < int(spec(k, kind).max) and k.money >= int(spec(k, kind).price)


static func buy(k: Karvon, kind: String) -> bool:
	if not may_buy(k, kind):
		return false
	k.money -= int(spec(k, kind).price)
	k.beasts[kind] += 1
	return true


static func resale(k: Karvon, kind: String) -> int:
	return roundi(spec(k, kind).price * k.world.camel.resale)


static func may_sell(k: Karvon, kind: String) -> bool:
	return k.state == Karvon.State.TOWN and k.beasts[kind] > 0 and k.load_weight() <= k.capacity() - int(spec(k, kind).carries)


static func sell(k: Karvon, kind: String) -> bool:
	if not may_sell(k, kind):
		return false
	k.beasts[kind] -= 1
	k.money += resale(k, kind)
	return true


## A lost fight may cost an animal: the donkeys are at the end of the line.
static func lose_one(k: Karvon) -> String:
	for kind: String in ["eshak", "arava", "ot"]:
		if k.beasts[kind] > 0:
			k.beasts[kind] -= 1
			return kind
	return ""


# --- the guide --------------------------------------------------------------

## A guide leads one trip along a road; the player rides second and watches.
## Oyto'ldi knows every track and asks for nothing.
static func guide_price(k: Karvon, road: String) -> int:
	if k.flags.get("oytoldi"):
		return 0
	return int(Road.preview(k, road).days) * int(k.world.guide.price)


static func hire_guide(k: Karvon, road: String) -> bool:
	var price := guide_price(k, road)
	if k.state != Karvon.State.TOWN or k.money < price:
		return false
	k.money -= price
	k.guide = {"road": road, "from": k.city, "who": "oytoldi" if k.flags.get("oytoldi") else "nurmat"}
	return true


static func has_guide(k: Karvon) -> bool:
	return not k.guide.is_empty()
