class_name News
extends RefCounted
## What happens in the world: a wedding, a fire, a flood, a new gang. News
## moves prices, dangers and tolls for a week or so, and always says why.
## data/news.json holds the texts and the numbers.


## Midnight: old news dies, and now and then something new happens.
static func pass_day(k: Karvon) -> void:
	k.news = k.news.filter(func(n: Dictionary) -> bool: return k.day <= n.until)
	if k.news.size() < int(k.world.news.max) and k.rng.randf() < 1.0 / k.world.news.every_days:
		_post(k)


## In town everybody talks about the town itself, and the caravanserai knows
## something from elsewhere. Zumrad's friends know three times as much.
static func arrive(k: Karvon) -> void:
	for n: Dictionary in k.news:
		if n.get("city") == k.city:
			n.known = true
	hear(k, int(k.world.news.heard) * (3 if k.flags.get("zumrad") else 1))


## The player learns up to `count` pieces of news from elsewhere. They are
## always true, but may be over by the time the caravan gets there. Returns
## what was new.
static func hear(k: Karvon, count: int) -> Array:
	var out := []
	var fresh := k.news.filter(func(n: Dictionary) -> bool: return not n.known)
	while count > 0 and not fresh.is_empty():
		out.append(fresh.pop_at(k.rng.randi() % fresh.size()))
		out[-1].known = true
		count -= 1
	return out


static func text(k: Karvon, n: Dictionary) -> String:
	var line: String = k.world.news_list[n.id].text
	if n.has("city"):
		return Loc.fill(line, {"shahar": k.world.map.places[n.city].name})
	if n.has("road"):
		return Loc.fill(line, {"yol": k.world.map.roads[n.road].name})
	for z: Dictionary in k.world.map.zones:
		if z.id == n.zone:
			return Loc.fill(line, {"yol": z.name})
	return line


## What news does to a price. With `on_day`: only what the player knows and
## what still holds that day.
static func factor(k: Karvon, city: String, good: String, on_day := -1) -> float:
	var f := 1.0
	for n: Dictionary in k.news:
		if n.get("city") == city and (on_day < 0 or (n.known and on_day <= n.until)):
			f *= k.world.news_list[n.id].goods.get(good, 1.0)
	return f


# --- inside -----------------------------------------------------------------

## Picks the least heard news first, so the same story does not come twice in
## a row, and never puts two on one town, land or road.
static func _post(k: Karvon) -> void:
	var options := []
	for id: String in k.world.news_list:
		var spec: Dictionary = k.world.news_list[id]
		for kind: String in ["cities", "zones", "roads"]:
			for where: String in spec.get(kind, []):
				var key: String = {"cities": "city", "zones": "zone", "roads": "road"}[kind]
				if not _is_open(k, key, where):
					continue
				if k.news.any(func(n: Dictionary) -> bool: return n.get(key) == where):
					continue
				options.append({"id": id, key: where, "times": k.seen.get("xabar " + id, 0)})
	if options.is_empty():
		return
	var least: int = options.map(func(o: Dictionary) -> int: return o.times).min()
	options = options.filter(func(o: Dictionary) -> bool: return o.times == least)
	var n: Dictionary = options[k.rng.randi() % options.size()]
	n.erase("times")
	k.seen["xabar " + n.id] = least + 1
	var spec: Dictionary = k.world.news_list[n.id]
	n.until = k.day + k.rng.randi_range(int(spec.days[0]), int(spec.days[1]))
	n.known = n.get("city") == k.city and k.state == Karvon.State.TOWN
	k.news.append(n)


static func _is_open(k: Karvon, key: String, where: String) -> bool:
	if key == "city":
		return where in k.open_cities()
	if k.flags.region < 2:
		return where in ["shoh_yoli", "qum_yoli", "qarnob"]
	if key == "road":
		return k.world.map.roads[where].ends.all(func(town: String) -> bool: return town in k.open_cities())
	return k.world.map.zones.any(func(z: Dictionary) -> bool: return z.id == where and int(z.region) <= int(k.flags.region))
