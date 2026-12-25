class_name Fort
extends RefCounted
## A fort of one's own in the open land: walls that grow, families that come,
## crafts, a bazaar and those who would like to have it all. Numbers and names:
## data/qala.json, the thoughts behind them: docs/KENGAYISH.md.
##   k.fort  {} or {site, step, people, hands: {job: n}, built: {job: level},
##            food, store: {good: units}, purse, next (family), raid (day), fell, news: []}


static func book(k: Karvon) -> Dictionary:
	return k.world.qala


static func on(k: Karvon) -> bool:
	return not k.fort.is_empty()


static func at(k: Karvon, place: String) -> bool:
	return on(k) and k.fort.site == place


static func step(k: Karvon) -> Dictionary:
	return book(k).steps[k.fort.step - 1]


static func site(k: Karvon) -> Dictionary:
	return book(k).sites[k.fort.site]


# --- walls and houses -------------------------------------------------------

## The three places the father has marked; the paper is in Samarqand (Q1).
static func may_found(k: Karvon, place: String) -> bool:
	return not on(k) and book(k).sites.has(place) and k.flags.has("qala_hujjat") and k.title >= int(book(k).title)


static func found(k: Karvon, place: String) -> bool:
	if not may_found(k, place) or k.money < int(book(k).steps[0].price):
		return false
	k.money -= int(book(k).steps[0].price)
	k.fort = {"site": place, "step": 1, "people": int(book(k).first), "hands": {"dehqon": 1}, "built": {"dehqon": 1},
		"food": float(book(k).food_first), "store": {}, "purse": 0.0, "next": 0.0, "raid": 0, "fell": 0, "news": []}
	return true


## The price of the next step, 0 at the top.
static func step_price(k: Karvon) -> int:
	return int(book(k).steps[k.fort.step].price) if k.fort.step < book(k).steps.size() else 0


static func grow(k: Karvon) -> bool:
	var price := step_price(k)
	if price < 1 or k.money < price:
		return false
	k.money -= price
	k.fort.step += 1
	if k.fort.step >= int(book(k).raid_from) and int(k.fort.raid) == 0:
		_next_raid(k)
	return true


static func built(k: Karvon, job: String) -> int:
	return int(k.fort.built.get(job, 0))


## 0 if it is finished; `open` says whether the fort is big enough for it.
static func build_price(k: Karvon, job: String) -> int:
	var prices: Array = book(k).jobs[job].price
	return int(prices[built(k, job)]) if built(k, job) < prices.size() else 0


static func open(k: Karvon, job: String) -> bool:
	return k.fort.step >= int(book(k).jobs[job].step)


static func build(k: Karvon, job: String) -> bool:
	var price := build_price(k, job)
	if price < 1 or not open(k, job) or k.money < price:
		return false
	k.money -= price
	k.fort.built[job] = built(k, job) + 1
	if idle(k) > 0:
		put(k, job, 1)
	return true


# --- people -----------------------------------------------------------------

static func hands(k: Karvon, job: String) -> int:
	return int(k.fort.hands.get(job, 0))


static func hands_most(k: Karvon, job: String) -> int:
	return built(k, job) * int(book(k).jobs[job].get("most", book(k).hands))


static func idle(k: Karvon) -> int:
	var busy := 0
	for job: String in k.fort.hands:
		busy += int(k.fort.hands[job])
	return int(k.fort.people) - busy


## One more or one less at this work.
static func put(k: Karvon, job: String, more: int) -> bool:
	var n := hands(k, job) + more
	if n < 0 or n > hands_most(k, job) or more > idle(k):
		return false
	k.fort.hands[job] = n
	return true


## Sends for a family of craftsmen: two on a visit at most.
static func call_family(k: Karvon) -> bool:
	if not may_call(k):
		return false
	k.money -= int(book(k).family)
	k.fort.people += 1
	k.fort.called = [k.day, _called(k) + 1]
	return true


static func may_call(k: Karvon) -> bool:
	return k.fort.people < int(step(k).homes) and _called(k) < int(book(k).family_most) and k.money >= int(book(k).family)


static func _called(k: Karvon) -> int:
	var c: Array = k.fort.get("called", [0, 0])
	return int(c[1]) if int(c[0]) == k.day else 0


## Bread that is made and eaten in a day.
static func bread(k: Karvon) -> Array:
	var spec: Dictionary = book(k).jobs
	return [hands(k, "dehqon") * float(spec.dehqon.food) * float(site(k).food), float(k.fort.people + hands(k, "soqchi") * int(spec.soqchi.eats))]


static func food_room(k: Karvon) -> float:
	return float(book(k).food_room) * float(step(k).homes)


## Wheat from the camels. Returns bales.
static func feed(k: Karvon, count: int) -> int:
	var n := mini(mini(count, k.cargo.don), ceili((food_room(k) - float(k.fort.food)) / float(book(k).don_food)))
	if n < 1:
		return 0
	k.paid.don -= Market.cost_of(k, "don", n)
	k.cargo.don -= n
	k.fort.food = minf(food_room(k), float(k.fort.food) + n * float(book(k).don_food))
	return n


# --- goods ------------------------------------------------------------------

## What one hand makes of it here in a day; `job` with "gives".
static func per_day(k: Karvon, job: String) -> float:
	return hands(k, job) * float(book(k).jobs[job].day)


static func stored(k: Karvon, good: String) -> int:
	return int(k.fort.store.get(good, 0.0))


static func stored_all(k: Karvon) -> float:
	var sum := 0.0
	for good: String in k.fort.store:
		sum += float(k.fort.store[good])
	return sum


static func room(k: Karvon) -> float:
	return maxf(0.0, float(step(k).room) - stored_all(k))


static func fetch(k: Karvon, good: String, count: int) -> int:
	var fits := int((k.capacity() - k.load_weight()) / k.world.goods[good].weight)
	var n := mini(count, mini(stored(k, good), fits))
	if n < 1:
		return 0
	k.fort.store[good] -= n
	k.cargo[good] += n
	return n


## Leaves goods for the bazaar of the fort: it sells them little by little.
static func leave(k: Karvon, good: String, count: int) -> int:
	var n := mini(mini(count, k.cargo[good]), int(room(k)))
	if n < 1:
		return 0
	k.paid[good] -= Market.cost_of(k, good, n)
	k.cargo[good] -= n
	k.fort.store[good] = float(k.fort.store.get(good, 0.0)) + n
	return n


static func take_purse(k: Karvon) -> int:
	var sum := int(k.fort.purse)
	k.fort.purse -= sum
	k.money += sum
	return sum


## What the bazaar turns over in a day.
static func market(k: Karvon) -> float:
	return hands(k, "rastachi") * float(book(k).jobs.rastachi.sells) * float(site(k).market) * float(k.fort.get("toll", 1.0))


# --- a day ------------------------------------------------------------------

static func pass_day(k: Karvon) -> void:
	if not on(k):
		return
	var f := k.fort
	var b := bread(k)
	f.food = minf(food_room(k), float(f.food) + b[0] - b[1])
	if f.food < 0.0:
		_hunger(k)
	for job: String in f.hands:
		if book(k).jobs[job].has("gives"):
			var good: String = book(k).jobs[job].gives
			f.store[good] = float(f.store.get(good, 0.0)) + minf(room(k), per_day(k, job))
	_sell(k)
	_families(k)
	_raids(k)


## The bazaar offers first what there is most of.
static func _sell(k: Karvon) -> void:
	var left := market(k)
	var goods: Array = k.fort.store.keys()
	goods.sort_custom(func(a: String, b: String) -> bool: return float(k.fort.store[a]) > float(k.fort.store[b]))
	for good: String in goods:
		var price := float(k.world.goods[good].price) * float(book(k).cheap)
		var n := minf(left / price, maxf(0.0, float(k.fort.store[good])))
		k.fort.store[good] -= n
		k.fort.purse += n * price
		left -= n * price
		if left < 1.0:
			return


## The purse buys bread; without a purse a family goes.
static func _hunger(k: Karvon) -> void:
	var f := k.fort
	var cost: float = -f.food * float(book(k).bread_price)
	f.food = 0.0
	if f.purse >= cost:
		f.purse -= cost
		return
	f.purse = 0.0
	if f.people > 1:
		_go(k, 1)
		_tell(k, "och", {"n": 1})


static func _families(k: Karvon) -> void:
	var f := k.fort
	if f.people >= int(step(k).homes) or f.food < f.people or k.day - int(f.fell) < 5:
		return
	f.next += (1.3 if hands(k, "tabib") > 0 else 1.0) * (float(book(k).free_years) if k.flags.get("qala_bojsiz") else 1.0)
	if f.next >= float(step(k).every) * float(site(k).come):
		f.next = 0.0
		f.people += 1
		if bread(k)[0] < bread(k)[1]: # who comes to a hungry place goes to the field first
			put(k, "dehqon", 1)
		_tell(k, "oila", {"n": 1})


## So many leave, the idle ones first.
static func _go(k: Karvon, count: int) -> void:
	var f := k.fort
	f.people -= mini(count, int(f.people) - 1)
	while idle(k) < 0:
		var most := ""
		for job: String in f.hands:
			if most == "" or f.hands[job] > f.hands[most]:
				most = job
		f.hands[most] -= 1


# --- those who come over the wall -------------------------------------------

static func _next_raid(k: Karvon) -> void:
	var every: Array = book(k).raid_every
	k.fort.raid = k.day + roundi(k.rng.randi_range(int(every[0]), int(every[1])) * float(site(k).raid))


static func raid_size(k: Karvon) -> int:
	var b := book(k)
	var riches: float = k.fort.purse
	for good: String in k.fort.store:
		riches += float(k.fort.store[good]) * float(k.world.goods[good].price)
	return int(b.raid_size[0]) + int(b.raid_size[1]) * int(k.fort.step) + mini(int(b.raid_more), int(riches / float(b.raid_rich)))


## The wall, the guards on it, and a little for everybody who can throw a stone.
static func defence(k: Karvon) -> float:
	return float(step(k).wall) + hands(k, "soqchi") * float(book(k).jobs.soqchi.guard) * Estate.power(k) + int(k.fort.people) * 0.08


## That they hold it alone; `more`: with him and his men.
static func chance(k: Karvon, more := 0.0) -> float:
	var ours := pow(defence(k) + more, 1.8)
	return ours / (ours + pow(raid_size(k), 1.8))


## Days until they are here, -1 if nobody has seen them yet.
static func threat(k: Karvon) -> int:
	if not on(k) or int(k.fort.raid) == 0 or k.day < int(k.fort.raid) - int(book(k).warn):
		return -1
	return int(k.fort.raid) - k.day


static func _raids(k: Karvon) -> void:
	if int(k.fort.raid) == 0:
		return
	if threat(k) == int(book(k).warn):
		_tell(k, "xavf", {"n": raid_size(k), "kun": int(book(k).warn), "p": roundi(chance(k) * 100.0)})
	elif k.day >= int(k.fort.raid):
		over(k, k.rng.randf() < chance(k))


## The raid is decided, by the number or by a battle he has led.
static func over(k: Karvon, held: bool) -> void:
	var size := raid_size(k)
	_next_raid(k)
	k.fort.fell = k.day if not held else int(k.fort.fell)
	if held:
		k.flags.qala_himoya = int(k.flags.get("qala_himoya", 0)) + 1
		k.add_rep("hokim", 0.25)
		_tell(k, "himoya", {"n": size})
		return
	var share: float = book(k).lost
	for good: String in k.fort.store:
		k.fort.store[good] *= 1.0 - share
	k.fort.purse *= 1.0 - share
	k.fort.food *= 1.0 - share
	var gone := 0 if hands(k, "tabib") > 0 else ceili(int(k.fort.people) * float(book(k).leave))
	_go(k, gone)
	_tell(k, "talandi", {"n": size, "p": roundi(share * 100.0), "oila": gone})


## What a quest brings to it.
static func gain(k: Karvon, what: Dictionary) -> void:
	if not on(k):
		return
	var f := k.fort
	f.people = maxi(1, int(f.people) + int(what.get("people", 0)))
	f.food = clampf(float(f.food) + float(what.get("food", 0.0)), 0.0, food_room(k))
	f.purse = maxf(0.0, float(f.purse) + float(what.get("purse", 0.0)))
	if what.has("toll"):
		f.toll = float(what.toll)
	if idle(k) < 0:
		_go(k, 0)


## Lines for him when he is reached next: [{what, slots}].
static func _tell(k: Karvon, what: String, slots: Dictionary) -> void:
	for old: Dictionary in k.fort.news:
		if old.what == what and what in ["oila", "och"]:
			old.slots.n += 1
			return
	k.fort.news.append({"what": what, "slots": slots})


static func news(k: Karvon) -> Array:
	if not on(k):
		return []
	var list: Array = k.fort.news
	k.fort.news = []
	return list


## For the standing among merchants: what could be sold again.
static func worth(k: Karvon) -> int:
	if not on(k):
		return 0
	var sum := float(k.fort.purse)
	for i in int(k.fort.step):
		sum += float(book(k).steps[i].price) * 0.6
	for good: String in k.fort.store:
		sum += float(k.fort.store[good]) * float(k.world.goods[good].price) * 0.7
	return roundi(sum)
