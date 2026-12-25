class_name Deals
extends RefCounted
## Deals between people: the handshake over a price, a promise to deliver,
## and goods taken on credit.


# --- the handshake ----------------------------------------------------------
# Once a stay the dallol shakes both hands over one good. The merchant has a
# hidden limit; the face tells roughly where it lies. Ask for too much twice
# and the talk is over.

## Returns the merchant's mood: 0 grim, 1 calm, 2 merry; -1 if the hand was
## already shaken today. `side` is "ol" (cheaper) or "sot" (dearer).
static func shake(k: Karvon, side: String, good: String) -> int:
	if not k.haggle.is_empty() or k.state != Karvon.State.TOWN:
		return -1
	var h: Dictionary = k.world.haggle
	var mood: int = k.rng.randi() % h.moods.size()
	var better: int = int(h_skill(k).haggle) * k.skills.muzokara
	k.haggle = {
		"side": side, "good": good, "mood": mood, "tries": int(h.tries), "won": 0,
		"limit": k.rng.randi_range(int(h.moods[mood][0]), int(h.moods[mood][1])) + better,
	}
	return mood


## Asks for `percent` better. "ha": agreed, "yoq": ask for less, "tamom": over.
static func ask(k: Karvon, percent: int) -> String:
	var h := k.haggle
	if h.is_empty() or h.tries < 1:
		return "tamom"
	if percent <= h.limit:
		h.won = percent
		h.tries = 0
		return "ha"
	h.tries -= 1
	return "yoq" if h.tries > 0 else "tamom"


## What the handshake is worth on this good now, 0.09 = nine percent.
static func gain(k: Karvon, side: String, good: String) -> float:
	if k.haggle.get("side") == side and k.haggle.get("good") == good:
		return k.haggle.won / 100.0
	return 0.0


static func h_skill(k: Karvon) -> Dictionary:
	return k.world.skills.muzokara


# --- promises ---------------------------------------------------------------

## Orders the player knows of: this town's, and with Zumrad's help all others.
static func known_orders(k: Karvon) -> Array:
	return k.orders.keys().filter(func(c: String) -> bool:
		return c == k.city or k.flags.get("zumrad", k.flags.region > 1))


## Gives the word to fill another town's order in time: a little more money
## and a better name, or a worse one. No promise at the buyer's own door.
static func promise(k: Karvon, city: String) -> bool:
	if city == k.city or not city in known_orders(k) or k.orders[city].promised:
		return false
	k.orders[city].promised = true
	return true


static func order_done(k: Karvon, city: String) -> void:
	if k.orders[city].promised:
		k.add_rep("savdogar", k.world.orders.promise_rep)
	Story.order_over(k, city, true)


static func order_over(k: Karvon, city: String) -> void:
	if k.orders[city].units > 0:
		if k.orders[city].promised and not k.orders[city].has("quest"):
			k.add_rep("savdogar", -1.0)
		Story.order_over(k, city, false)
	k.orders.erase(city)


## Sells to a village the caravan is passing. Returns units sold.
static func sell_to_village(k: Karvon, place: String, count := 999) -> int:
	var a: Dictionary = k.asks.get(place, {})
	if a.is_empty() or k.day > a.until:
		return 0
	var n := mini(count, mini(a.units, k.cargo[a.good]))
	if n < 1:
		return 0
	var cost := Market.cost_of(k, a.good, n)
	k.money += n * int(a.price)
	k.xp += maxi(0, n * int(a.price) - cost)
	k.cargo[a.good] -= n
	k.paid[a.good] -= cost
	a.units -= n
	return n


# --- goods on credit --------------------------------------------------------

## How much the merchants trust the caravan with today.
static func credit_limit(k: Karvon) -> int:
	return int(k.world.credit.limit[clampi(k.rank("savdogar"), 0, 3)]) if k.credit.is_empty() else 0


## Takes goods now, to be paid within the days of data/world.json. Returns units taken.
static func buy_on_credit(k: Karvon, good: String, count: int) -> int:
	var limit := credit_limit(k)
	var done := 0
	var sum := 0
	while done < count and Market.may_buy(k, good):
		var cost := roundi(Market.buy_price(k, good) * (1.0 + k.world.credit.extra))
		if sum + cost > limit:
			break
		sum += cost
		Market.take(k, good, cost)
		k.today[good].credit += 1
		done += 1
	if done > 0:
		k.credit = {"sum": sum, "until": k.day + int(k.world.credit.days), "late": false}
	return done


static func pay_credit(k: Karvon) -> bool:
	if k.credit.is_empty() or k.state != Karvon.State.TOWN or k.money < k.credit.sum:
		return false
	k.money -= k.credit.sum
	k.credit = {}
	return true


## After the last day the merchants of any town take what is there and tell
## everybody. So not paying never pays.
static func settle(k: Karvon) -> void:
	if k.credit.is_empty() or k.day <= k.credit.until:
		return
	if not k.credit.late:
		k.credit.late = true
		k.add_rep("savdogar", -1.0)
	var taken := mini(k.money, k.credit.sum)
	k.money -= taken
	k.credit.sum -= taken
	if k.credit.sum <= 0:
		k.credit = {}


# --- other people's goods ---------------------------------------------------
# Carrying for a fee needs camels but no money. It is how a poor caravan gets
# on its feet again, and what fills the camels of a small one.

static func post_loads(k: Karvon) -> void:
	var f: Dictionary = k.world.freight
	k.loads = []
	for road: String in Road.options(k):
		if not k.world.map.roads[road].has("post") or k.rng.randf() > f.chance:
			continue
		var days := ceili((k.world.map.roads[road].length - Road.SLACK) / k.world.map.speed)
		var hurry: bool = k.rng.randf() < f.hurry_chance
		var weight := 5 * k.rng.randi_range(2, maxi(2, int(k.capacity() * f.most / 5.0)))
		k.loads.append({
			"to": Road.other_end(k, road), "weight": weight, "lost": 0.0,
			"pay": roundi(weight * days * f.rate * (f.hurry if hurry else 1.0)),
			"until": k.day + (days - 1 if hurry else days + 4),
		})


static func take_load(k: Karvon, i: int) -> bool:
	if not k.freight.is_empty() or k.load_weight() + k.loads[i].weight > k.capacity():
		return false
	k.freight = k.loads.pop_at(i)
	return true


## Hands the goods over. What was robbed on the way is taken off the fee; too
## late or half empty means no fee and a worse name.
static func deliver(k: Karvon) -> void:
	var f := k.freight
	if f.is_empty() or (k.city != f.to and k.day <= f.until + 10):
		return
	k.freight = {}
	if k.city == f.to and k.day <= f.until and f.lost < k.world.freight.broken:
		var pay := roundi(f.pay * (1.0 - f.lost))
		k.money += pay
		k.xp += pay
	else:
		k.add_rep("savdogar", -0.5)


# --- the toll ---------------------------------------------------------------

static func toll_rate(k: Karvon, road := "") -> float:
	var t: Dictionary = k.world.tamga
	var rate: float = t.rate
	if k.rank("hokim") >= 1:
		rate = k.world.rep.tamga_low
	elif k.rank("hokim") <= -2:
		rate = k.world.rep.tamga_high
	rate = maxf(0.0, rate - h_skill(k).tamga * k.skills.muzokara)
	for n: Dictionary in k.news:
		if road != "" and n.get("road") == road:
			rate *= k.world.news_list[n.id].get("tax", 1.0)
	return rate * Raid.toll_times(k)


## A paid toll holds for ten days and as much cargo as was shown.
static func covered(k: Karvon) -> float:
	return k.tamga.value if k.tamga.get("until", 0) >= k.day else 0.0


static func toll(k: Karvon, road := "") -> int:
	return roundi(maxf(0.0, k.cargo_value() - covered(k)) * toll_rate(k, road))


## Pays `times` the toll, in goods if the purse is short, and gets the receipt.
static func pay_toll(k: Karvon, road := "", times := 1.0) -> void:
	Effects.pay(k, roundi(toll(k, road) * times))
	var days: float = k.world.tamga.valid * (k.world.rep.receipt_longer if k.rank("hokim") >= 2 else 1.0)
	k.tamga = {"value": maxf(k.cargo_value(), covered(k)), "until": k.day + int(days)}


## Leads the caravan round the post. Returns true if nobody saw it.
static func slip_past(k: Karvon) -> bool:
	var t: Dictionary = k.world.tamga
	if covered(k) >= k.cargo_value():
		return true
	if k.rng.randf() >= t.caught - k.world.skills.iztoparlik.dodge * k.skills.iztoparlik:
		return true
	Effects.pay(k, roundi(k.cargo_value() * t.fine))
	k.add_rep("hokim", -1.0)
	return false
