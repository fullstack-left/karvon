class_name Story
extends RefCounted
## Quests. data/story.json says what each one needs, where it begins, what it
## waits for and how it can end. This file only keeps the books, so a quest is
## changed or added without touching the code.
##
## A quest without "wait" is a scene: the player picks one of its ends. One
## with "wait" ends by itself: goods sold, an order filled, a place reached.


static func begin(k: Karvon) -> void:
	k.flags.qarz = 2000
	for id: String in k.world.story.quests:
		if k.world.story.quests[id].get("at_once"):
			start(k, id)


static func is_done(k: Karvon, id: String) -> bool:
	return k.quests.get(id, {}).get("done", false)


## Quests that can begin at this place now.
static func open(k: Karvon, place: String) -> Array:
	return k.world.story.quests.keys().filter(func(id: String) -> bool:
		var q: Dictionary = k.world.story.quests[id]
		return (q.place == place or q.place == "qala" and Fort.at(k, place)) and not k.quests.has(id) and (Outlaw.on(k) if q.get("suho") else k.flags.has("qarz")) and Effects.fits(k, q.get("need", {})))


static func start(k: Karvon, id: String) -> void:
	var q: Dictionary = k.world.story.quests[id]
	k.quests[id] = {"done": false, "have": 0, "until": k.day + int(q.days) if q.has("days") else 0}
	Effects.apply(k, q.get("start", {}))
	if q.has("order"):
		k.orders[q.order.city] = {
			"good": q.order.good, "units": int(q.order.units), "until": k.day + int(q.order.days),
			"promised": true, "quest": id,
		}


## Ends the player can pick now. Empty while the quest waits for something.
static func endings(k: Karvon, id: String) -> Array:
	var q: Dictionary = k.world.story.quests[id]
	if q.has("wait"):
		return []
	return q.ends.keys().filter(func(e: String) -> bool:
		return not q.ends[e].get("hidden") and Effects.fits(k, q.ends[e].get("need", {})))


## Ends the quest and returns what the player reads. An end can roll the dice
## ("p") or lead to a fight ("fight"); both go on to one of two other ends.
static func finish(k: Karvon, id: String, end: String) -> String:
	var e: Dictionary = k.world.story.quests[id].ends[end]
	if e.has("p"):
		return finish(k, id, e.yes if k.rng.randf() < Events.chance(k, e) else e.no)
	if e.has("fight"):
		return finish(k, id, e.yes if Bandits.duel(k, int(e.fight)) else e.no)
	k.quests[id].done = true
	k.quests[id].end = end
	Effects.apply(k, e.get("fx", {}))
	return e.text


## How much of the father's caravanserai is bought back: 0 nothing, 1 the yard,
## 2 the stable, 3 the whole house.
static func home(k: Karvon) -> int:
	return 3 if k.flags.get("saroy") else (2 if k.flags.get("tuyaxona") else (1 if k.flags.get("hovli") else 0))


## The next step of the story in one sentence.
static func journal(k: Karvon) -> String:
	for id: String in k.world.story.quests:
		var q: Dictionary = k.world.story.quests[id]
		if not q.get("main") or is_done(k, id) or q.get("suho", false) != Outlaw.on(k):
			continue
		var need: Dictionary = q.get("need", {})
		if k.quests.has(id) or need.get("done", []).all(func(other: String) -> bool: return is_done(k, other)):
			return q.journal
	return k.world.story.free if not Outlaw.on(k) else k.world.story.free_suho


# --- what the other rules report --------------------------------------------

static func sold(k: Karvon, good: String, units: int) -> void:
	for id in _waiting(k, "sold"):
		var want: Dictionary = k.world.story.quests[id].wait.sold
		if want.city == k.city and want.good == good:
			k.quests[id].have += units
			if k.quests[id].have >= int(want.units):
				finish(k, id, "ulgurdi")


static func order_over(k: Karvon, city: String, filled: bool) -> void:
	var id: String = k.orders[city].get("quest", "")
	if id != "" and not is_done(k, id):
		finish(k, id, "ulgurdi" if filled else "kechikdi")


static func reached(k: Karvon, place: String) -> void:
	for id in _waiting(k, "reach"):
		if k.world.story.quests[id].wait.reach == place:
			finish(k, id, "ulgurdi")
	for id in _waiting(k, "bring"):
		var want: Dictionary = k.world.story.quests[id].wait.bring
		if want.city == place and k.cargo[want.good] >= int(want.units):
			finish(k, id, "ulgurdi")


static func pass_day(k: Karvon) -> void:
	for id: String in k.quests:
		if not k.quests[id].done and k.quests[id].until > 0 and k.day > k.quests[id].until:
			finish(k, id, "kechikdi")


## The chief who waits in this land for the caravan, or "".
static func boss(k: Karvon, zone: String, passed: Array) -> String:
	if not k.flags.has("qarz"):
		return ""
	for id: String in k.world.story.bosses:
		var b: Dictionary = k.world.story.bosses[id]
		var here: bool = b.near in passed if b.has("near") else b.zone == zone
		if here and not k.flags.has("boshliq_" + id) and Effects.fits(k, b.need):
			return id
	return ""


static func boss_met(k: Karvon, id: String, how: String) -> void:
	if k.world.story.bosses.has(id):
		k.flags["boshliq_" + id] = how
		if how == "yengildi":
			k.add_rep("qaroqchi", 1.0)
			k.places[k.world.story.bosses[id].lair] = true


static func _waiting(k: Karvon, what: String) -> Array:
	return k.quests.keys().filter(func(id: String) -> bool:
		return not k.quests[id].done and k.world.story.quests[id].get("wait", {}).has(what))
