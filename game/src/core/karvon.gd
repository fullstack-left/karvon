class_name Karvon
extends RefCounted
## One journey: everything the game remembers and the simplest rules on it.
## The other files hold the rest of the rules and work on this object:
##   Land    – the map: ways, lands, places     Road    – days, water, arrival
##   Market  – prices, orders, villages         Bandits – a meeting on the road
##   News    – why prices and dangers change    Events  – what else happens there
##   Deals   – handshakes, credit, freight      Story   – quests and the journal
##   Ledger  – what each trip has brought       Estate  – titles, workshops, inns, arms
##   Effects – what a choice changes     Beasts  – donkeys, horses, carts, the guide
## Every number and text lives in game/data/*.json. No rule needs a picture, so
## bots can play the whole game without one.

enum State { TOWN, ROAD, WARNING, BANDITS, EVENT }

const GROUPS: Array[String] = ["savdogar", "kochmanchi", "hokim", "qaroqchi"]

## What a saved game is made of. A new field that must survive goes here too.
const SAVED: Array[String] = [
	"state", "city", "day", "money", "camels", "guards", "skins", "water", "cargo", "paid", "today",
	"rep", "xp", "skills", "flags", "shift", "news", "orders", "credit", "tamga", "haggle", "bonus",
	"trip", "gang", "event", "seen", "calm_until", "grudge", "quests", "clues", "places", "log", "asks",
	"freight", "loads", "beasts", "guide", "history", "ledger", "title", "shops", "inns", "arms",
	"board", "jobs", "jobs_over", "second", "infamy", "fort", "outlaw",
]

var world: Dictionary # data/*.json, shared by all games and never changed
var rng := RandomNumberGenerator.new()
var state := State.TOWN
var city := ""
var day := 1
var money := 0
var camels := 0
var beasts := Beasts.none() # kind -> how many, see Beasts
var guide := {} # {road, from, who}: hired for this trip
var board := {} # town -> what hangs at its gate, see Board
var jobs: Array = [] # errands taken
var jobs_over: Array = [] # [job, done?], until the player has read it
var infamy := 0.0 # what is said of him on the roads, see Raid
var fort := {} # a fort of one's own, see Fort
var outlaw := {} # he is no merchant at all, see Outlaw
var second := {} # a caravan that goes by itself, see Second
var history := {} # town -> good -> prices of the last days, see Market.recall
var ledger: Array = [] # what everything was worth at each gate, see Ledger
var title := 0 # standing among merchants, see Estate
var shops := {} # city -> {level, stock, raw}: workshops of one's own
var inns := {} # city -> {level, purse, store, paid}: and inns
var arms := {} # kind -> level
var guards := 0
var skins := 0 # extra water skins, one day each
var water := 0.0 # days of water left
var cargo := {} # good -> units
var paid := {} # good -> what the units on board cost together
var today := {} # good -> {units, cost, credit}: bought during this stay
var rep := {} # group -> -3..3
var xp := 0 # profit made by trade, in tanga
var skills := {} # skill -> level
var flags := {} # facts of the story: "bahrom": true, "qarz": 2000
var shift := {} # city -> good -> how far trading moved the price
var news: Array = [] # [{id, city or road or zone, until, known}]
var orders := {} # city -> {good, units, until, promised}
var asks := {} # village on the road -> {good, units, price, until}
var credit := {} # {sum, until}: goods taken without paying
var freight := {} # {to, weight, pay, until, lost}: other people's goods on board
var loads: Array = [] # freight offered in this town
var tamga := {} # {value, until}: the paid toll covers this much cargo
var haggle := {} # this stay's handshake, see Deals
var bonus := {} # one-time gains: "fight", "sell"
var trip := {} # the way being travelled, see Road
var gang := {} # the bandits in front of the caravan, see Bandits
var event := {} # {id, quiz}: waiting for a choice
var seen := {} # event or news id -> {times, day}
var calm_until := 0 # no attack before this day
var grudge := 0 # fights lost in a row
var quests := {} # id -> {state, until, end}, see Story
var clues: Array = [] # where the forty camels stopped
var places := {} # places found on the map
var log := {} # days, trips and money of the journey, for the balance tests


static func load_world() -> Dictionary:
	var w := _json("world")
	w.map = Land.prepare(_json("map"))
	w.news_list = _json("news")
	w.event_list = _json("events")
	w.story = _json("story")
	w.mulk = _json("mulk")
	w.taxta = _json("taxta")
	w.bandit = _json("qaroqchi")
	w.qala = _json("qala")
	return w


## Without a story every road is open from the first day: the balance bots
## trade that way.
func _init(world_data: Dictionary, seed_value := 0, with_story := false) -> void:
	world = world_data
	rng.seed = seed_value
	city = world.start.city
	money = int(world.start.money)
	camels = int(world.start.camels)
	guards = int(world.start.guards)
	skins = int(world.start.skins)
	for group in GROUPS:
		rep[group] = 0.0
	for skill: String in world.skills:
		skills[skill] = 0
	for good: String in world.goods:
		cargo[good] = 0
		paid[good] = 0
	for c: String in world.cities:
		shift[c] = {}
		for good: String in world.goods:
			shift[c][good] = 0.0
	Market.recall(self, with_story)
	water = water_room()
	log = {"trips": 0, "attacks": 0, "gifts": 0, "events": 0}
	flags.region = 1 if with_story else 2
	if with_story:
		Story.begin(self)
	Market.arrive(self)


## Towns the story has already opened.
func open_cities() -> Array:
	return world.cities.keys().filter(
			func(c: String) -> bool: return world.map.places[c].region <= flags.region)


## Goods the merchants of the opened lands know: steel and atlas come with the east.
func open_goods() -> Array:
	return world.goods.keys().filter(func(good: String) -> bool: return int(world.goods[good].get("region", 1)) <= int(flags.region))


# --- totals -----------------------------------------------------------------

func capacity() -> int:
	return camels * camel_carries() + Beasts.carries(self)


func camel_carries() -> int:
	return int(world.camel.carries + world.skills.parvarish.carries * skills.parvarish
			+ (1 if flags.get("tuyaxona") else 0))


func load_weight() -> int:
	var sum := 0
	for good: String in cargo:
		sum += cargo[good] * int(world.goods[good].weight)
	return sum + int(freight.get("weight", 0))


## How full the caravan is, 0..1.
func fullness() -> float:
	return float(load_weight()) / maxi(1, capacity())


func has_room(good: String) -> bool:
	return load_weight() + int(world.goods[good].weight) <= capacity()


## Worth of the cargo at everyday prices: tolls and ransoms go by this.
func cargo_value() -> float:
	var sum := 0.0
	for good: String in cargo:
		sum += cargo[good] * world.goods[good].price
	return sum


## The same, as bandits see it: silk draws them, salt does not.
func cargo_heat() -> float:
	var sum := 0.0
	for good: String in cargo:
		sum += cargo[good] * world.goods[good].price * world.goods[good].heat
	return sum


## Days of water: the skins, and one more day if nomads show their wells.
func water_room() -> float:
	return world.water.base + skins + (1 if rank("kochmanchi") >= 2 else 0)


func camels_max() -> int:
	return (20 if flags.get("tuyaxona") else int(world.camel.max)) + Estate.more_camels(self)


## One day of feed. The yard at home (quest S1) gives a fifth of it.
func feed() -> int:
	return ceili((camels * world.camel.feed + Beasts.feed(self)) * (0.8 if flags.get("hovli") else 1.0)
			* (1.0 - world.skills.parvarish.feed * skills.parvarish))


## One day of wages. Bahrom's two men ask nothing in the first month.
func wages() -> int:
	return maxi(0, guards - (2 if day <= flags.get("tekin_kun", 0) else 0)) * int(world.guard.wage)


## Too poor to trade: time for the game to name the three ways out, which are
## freight for others, selling a camel and work in the caravanserai.
func is_broke() -> bool:
	return money + cargo_value() < world.broke


# --- standing and skills ----------------------------------------------------

## -3..3 in whole steps, the way the rules read it.
func rank(group: String) -> int:
	return int(rep[group])


func add_rep(group: String, change: float) -> void:
	rep[group] = clampf(rep[group] + change, -3.0, 3.0)
	if rank("kochmanchi") >= 1: # nomads who know the caravan name their wells
		for place: String in world.map.wells:
			if world.map.places[place].region <= flags.region:
				places[place] = true


## Every level is a skill point; there are fewer points than skills to learn.
func points() -> int:
	var level := 0
	for goal: float in world.xp:
		level += int(xp >= goal)
	for skill: String in skills:
		level -= skills[skill]
	return level


func learn(skill: String) -> bool:
	if points() < 1 or skills[skill] >= int(world.skills[skill].levels):
		return false
	skills[skill] += 1
	return true


# --- in town ----------------------------------------------------------------

func camel_price() -> int:
	return roundi(world.camel.price * (0.75 if flags.get("tuyaxona") else 1.0))


func buy_camel() -> bool:
	return camels < camels_max() and _hire("camels", camel_price())


## A camel can be sold when money runs out, but never the last two.
func sell_camel() -> bool:
	if state != State.TOWN or camels <= 2 or load_weight() > capacity() - camel_carries():
		return false
	camels -= 1
	money += roundi(world.camel.price * world.camel.resale)
	return true


func hire_guard() -> bool:
	return guards < Estate.guards_max(self) and _hire("guards", int(world.guard.price))


func buy_skin() -> bool:
	if skins >= int(world.water.skins_max) or not _hire("skins", int(world.water.skin_price)):
		return false
	water = water_room()
	return true


## A few days' work in the caravanserai: nobody is ever stuck without money.
func work() -> void:
	if state == State.TOWN:
		money += int(world.work.pay)
		for i in int(world.work.days):
			pass_day()
		Market.arrive(self)


## Midnight: prices move, orders and news come and go.
func pass_day() -> void:
	day += 1
	Estate.pass_day(self)
	News.pass_day(self)
	Market.pass_day(self)
	Story.pass_day(self)
	Board.pass_day(self)
	Second.pass_day(self)
	Raid.pass_day(self)
	Fort.pass_day(self)


# --- saving -----------------------------------------------------------------

func to_save() -> PackedByteArray:
	var data := {"version": 1, "rng": rng.state, "seed": rng.seed}
	for field in SAVED:
		data[field] = get(field)
	return var_to_bytes(data)


static func from_save(world_data: Dictionary, bytes: PackedByteArray) -> Karvon:
	var data: Dictionary = bytes_to_var(bytes)
	var k := Karvon.new(world_data)
	for field in SAVED:
		if data.has(field):
			k.set(field, _fill(data[field], k.get(field)))
	k.rng.seed = data.seed
	k.rng.state = data.rng
	return k


# --- inside -----------------------------------------------------------------

## An older save knows nothing of goods, towns and animals that came later.
static func _fill(saved: Variant, fresh: Variant) -> Variant:
	if saved is Dictionary and fresh is Dictionary:
		for key: Variant in fresh:
			saved[key] = _fill(saved[key], fresh[key]) if saved.has(key) else fresh[key]
	return saved


func _hire(what: String, price: int) -> bool:
	if state != State.TOWN or money < price:
		return false
	money -= price
	set(what, get(what) + 1)
	return true


static func _json(file: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://data/%s.json" % file))
