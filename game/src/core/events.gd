class_name Events
extends RefCounted
## What else happens on the way. data/events.json holds the texts, the choices
## and what they change; this file picks an event and carries the choice out.


## The event of this day, or "". A storm depends on the land; everything else
## comes on one day in five, the least seen first, so nothing repeats soon.
static func roll(k: Karvon, zone: Dictionary) -> String:
	if k.rng.randf() < zone.get("storm", 0.0):
		return "V01"
	if zone.danger <= 0 or k.rng.randf() >= k.world.events.per_day:
		return ""
	var least := 99
	var options: Array[String] = []
	for id: String in k.world.event_list:
		var spec: Dictionary = k.world.event_list[id]
		var before: Dictionary = k.seen.get(id, {"times": 0, "day": -99})
		if spec.get("storm") or not zone.id in spec.get("where", [zone.id]) or not Effects.fits(k, spec.get("need", {})):
			continue
		if (spec.get("once") and before.times > 0) or k.day - before.day < int(k.world.events.rest_days):
			continue
		if before.times < least:
			least = before.times
			options.clear()
		if before.times == least:
			options.append(id)
	return options[k.rng.randi() % options.size()] if not options.is_empty() else ""


static func begin(k: Karvon, id: String) -> void:
	var spec: Dictionary = k.world.event_list[id]
	k.seen[id] = {"times": k.seen.get(id, {"times": 0}).times + 1, "day": k.day}
	k.log.events += 1
	k.event = {"id": id}
	if spec.has("quiz"):
		var order := [0, 1, 2]
		for i in 2:
			order.push_back(order.pop_at(k.rng.randi() % 3))
		k.event.quiz = k.rng.randi() % spec.quiz.size()
		k.event.order = order
	k.state = Karvon.State.EVENT


static func text(k: Karvon) -> String:
	var spec: Dictionary = k.world.event_list[k.event.id]
	return spec.text.replace("{topishmoq}", spec.quiz[k.event.quiz].q) if spec.has("quiz") else spec.text


## [{text, open}] in the order that choose() counts.
static func choices(k: Karvon) -> Array:
	var spec: Dictionary = k.world.event_list[k.event.id]
	if spec.has("quiz"):
		return k.event.order.map(func(i: int) -> Dictionary:
			return {"text": spec.quiz[k.event.quiz].a[i], "open": true})
	return spec.choices.map(func(c: Dictionary) -> Dictionary:
		return {"text": c.text, "open": Effects.fits(k, c.get("need", {}))})


## Chance that a choice turns out well. The load, a skill or a friend can
## move it: {"p": 0.9, "mods": {"load": -0.6, "bahrom": 0.2}}
static func chance(k: Karvon, c: Dictionary) -> float:
	var p: float = c.get("p", 1.0)
	for what: String in c.get("mods", {}):
		var v: float = c.mods[what]
		if what == "load":
			p += v * k.fullness()
		elif k.skills.has(what):
			p += v * k.skills[what]
		elif what == "xafa":
			p += v if k.flags.get("xafa", 0) >= k.day else 0.0
		elif k.flags.get(what):
			p += v
	return p


## Carries out choice `i` and returns what the player reads.
static func choose(k: Karvon, i: int) -> String:
	var spec: Dictionary = k.world.event_list[k.event.id]
	var c: Dictionary = spec if spec.has("quiz") else spec.choices[i]
	var well: bool = k.event.order[i] == 0 if spec.has("quiz") else k.rng.randf() < chance(k, c)
	var out: Dictionary = c.out[0] if well or c.out.size() == 1 else c.out[1]
	k.state = Karvon.State.ROAD if not k.trip.is_empty() else Karvon.State.TOWN
	Effects.apply(k, out.get("fx", {}))
	if k.event.has("offer"):
		k.state = Karvon.State.EVENT
	else:
		k.event = {}
	return out.text


## Buys from the merchant met on the road. Returns units bought.
static func take_offer(k: Karvon, count := 99) -> int:
	var o: Dictionary = k.event.get("offer", {})
	if o.is_empty():
		return 0
	var cost := roundi(k.world.goods[o.good].price * (1.0 - o.cut))
	var done := 0
	while done < mini(count, o.units) and k.money >= cost and k.has_room(o.good):
		k.money -= cost
		k.cargo[o.good] += 1
		k.paid[o.good] += cost
		done += 1
	k.event = {}
	k.state = Karvon.State.ROAD
	return done
