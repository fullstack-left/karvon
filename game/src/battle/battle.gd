class_name Battle
extends Node3D
## A battle that is fought, not thrown. The camels kneel in a ring with their
## bales, the guards stand round them, the player is the leader. Bandits want
## the bales: one who reaches a camel needs a few seconds to untie one and then
## runs for it. Struck down on the way he drops it and it comes back.
##
## In a raid it is the other way round: the chest is theirs, nobody steals; a
## strange caravan that we fall upon is defended the same way ("karvon"). Before
## one's own fort ("qala") the gate stands for the bales: five boards to break.
## Knows nothing of fingers and buttons, so tests can fight it too.

signal over(won: bool)

const RING := 3.7 # metres: where the camels lie
const EDGE := 23.0 # who runs so far is gone
const CROWD := 0.85 # nobody stands closer
const TOKENS := 2 # so many strike at the leader at a time

var game: Game
var world: World
var k: Karvon
var book: Dictionary
var middle := Vector2.ZERO
var way := 0.0
var hero: Fighter # of the player who holds this telephone
var ours: Array[Fighter] = []
var theirs: Array[Fighter] = []
var coming: Array[String] = []
var camels: Array[Camel] = []
var packs: Array[int] = [] # 0 on the camel, 1 on somebody's back, 2 lost
var stick: Vector2:
	get: return captain.stick
	set(to): captain.stick = to
var shield: bool:
	get: return captain.shield
	set(on): captain.shield = on
var arrows: int:
	get: return captain.arrows
	set(n): captain.arrows = n
var mode := "himoya" # or "uya", "karvon", "qala", "navkar" (soldiers in the open field)
var raid := false
var order := "saf" # what the guards were told: "saf", "hujum", "yonimda"
var towers := 0 # archers on the wall, "qala" only
var all := 0
var beaten := 0
var fallen := 0 # guards
var broken := false # they run
var ended := false
var minds := Minds.new(self) # what the others want
var captain := Captain.new(self) # what the leader is told to do
var captains: Array[Captain] = [captain] # and the other players
var word := Callable() # says(key) for the window, may be missing
var shake := 0.0
var marks := Marks.new()
var flights := Flights.new(self) # arrows and horses without riders
var slow := 0.0 # a heavy blow holds the time for a moment
var _after := 0.0 # seconds since it was decided
var _won := false
var _chief := "" # his model
var heavier := 1.0 # they are more than one sees
var _wait := 1.6 # until the next of them come
var model_of_hero := "karvonboshi"


func _init(owner_game: Game, size: int, chief: String, camp := Vector2.INF, other: Karvon = null, kind := "") -> void:
	game = owner_game
	world = game.world
	k = game.k if other == null else other
	book = JSON.parse_string(FileAccess.get_file_as_string("res://data/jang.json"))
	mode = kind if kind != "" else ("uya" if camp != Vector2.INF else "himoya")
	raid = mode in ["uya", "karvon", "navkar"]
	middle = camp if camp != Vector2.INF else _field()
	way = (camp - world.rider.place).angle() if raid else world.rider.heading
	all = mini(size, int(book.most))
	for i in all:
		var march: Array = book.escort if mode in ["karvon", "navkar"] else (book.march if k.title < 2 else book.march_big)
		coming.append(march[i % march.size()])
	if chief != "":
		coming[0] = "boshliq"
	_chief = chief
	if Outlaw.on(k):
		model_of_hero = "qaroqchi_2"
	heavier = pow(float(size) / all, 0.7) * (1.0 + book.title_hp * k.title)


## Level, dry and free ground, as near as there is.
func _field() -> Vector2:
	var at := world.rider.place
	var best := at
	var least := INF
	for i in 25:
		var spot := at + (Vector2.ZERO if i == 0 else Vector2.from_angle(i * 2.4) * (4.0 + i * 1.6))
		var bad := i * 0.4
		for j in 10:
			var p := spot + Vector2.from_angle(j * TAU / 10.0) * (5.0 if j % 2 else 11.0)
			bad += absf(world.ground.height(p) - world.ground.height(spot)) * 2.0
			bad += 6.0 if world.places.solid(p) else 0.0
			bad += 20.0 if world.ground.height(p) < Ground.WATER + 0.3 else 0.0
		if bad < least:
			least = bad
			best = spot
	return best


func _ready() -> void:
	add_child(marks)
	_kneel(0 if mode in ["uya", "navkar"] else (int(book.packs) if mode != "himoya" else clampi(k.camels, 2, int(book.packs))))
	_line_up()


## The ring of camels with their bales, or the boards of a gate.
func _kneel(n: int) -> void:
	for i in n if mode != "qala" else 0:
		var a := TAU * (i + 0.5) / n
		var c := Camel.new(["oqbosh", "toq", "oddiy", "toq", "oddiy"][i], false)
		c.position = world.ground.spot(middle + Vector2.from_angle(way + a) * RING)
		c.rotation.y = way + a + PI / 2.0 - PI / 2.0
		c.resting = true
		add_child(c)
		c.carry(mode == "karvon" or k.cargo_value() > 0.0 or not k.freight.is_empty())
		c.step(0.0, 0.0, 10.0)
		c.player.play("yotish")
		c._clip = "yotish"
		camels.append(c)
	for i in n:
		packs.append(0)


## He and his guards in front of them.
func _line_up() -> void:
	hero = _join("hero", book.hero, model_of_hero, false, middle + Vector2.from_angle(way) * (RING + 2.6 if not raid else (-9.0 if mode != "karvon" else -12.0)))
	captain.take(hero)
	var helpers: Array[String] = []
	if k.flags.get("bahrom") and k.guards > 0:
		helpers.append("bahrom")
	var men := maxi(0, k.guards - helpers.size())
	var mates: Array = book.kinds.qoriqchi.models if not Outlaw.on(k) else Band.faces()
	var stand := mini(men, int(book.ours_most) - helpers.size())
	for i in stand:
		helpers.append("qoriqchi")
	for i in helpers.size():
		var spec: Dictionary = book.kinds[helpers[i]]
		var a := way + (1.0 if i % 2 else -1.0) * (0.75 + 0.62 * (i / 2))
		var at := middle + (Vector2.from_angle(a) * (RING + 2.0) if not raid else Vector2.from_angle(way) * (-10.5 if mode != "karvon" else -13.5) + Vector2.from_angle(way + PI / 2.0) * (i - helpers.size() / 2.0) * 1.7)
		var man := _join(helpers[i], spec, mates[i % mates.size()] if helpers[i] == "qoriqchi" else spec.models[0], false, at)
		if helpers[i] == "qoriqchi" and stand > 0:
			man.most *= pow(float(men) / stand, 0.6) # more men than one can see
			man.hp = man.most
	if raid:
		_wait = 0.0


## Two who fight hold each other and would never be let go of.
func _exit_tree() -> void:
	for f in ours + theirs:
		f.target = null


func _join(kind: String, spec: Dictionary, model: String, foe: bool, at: Vector2) -> Fighter:
	var arms: Dictionary = k.arms
	var tough: float = heavier if foe else (1.0 + 0.28 * int(arms.get("sovut", 0))) * (1.0 + 1.5 * Bandits.spirit(k))
	var strong: float = 1.0 + book.title_hurt * k.title if foe else 1.0 + 0.25 * int(arms.get("qilich", 0))
	var f := Fighter.new(kind, spec, model, foe, tough, strong)
	f.place = at
	f.way = way if not foe else (middle - at).angle()
	add_child(f.node())
	(theirs if foe else ours).append(f)
	f.step(0.0, world.ground, world.rig.camera.position)
	return f


## Everything that is ever seen in a battle, in one picture (see Warm).
func rehearse() -> void:
	_wait = 0.0
	var at := world.rider.place + Vector2.from_angle(way) * 6.0
	_arrive(0.0)
	for f in ours + theirs:
		f.place = at + Vector2(randf_range(-3, 3), randf_range(-3, 3))
	hero._arm(true)
	hero.shoulder()
	loose(hero, at, 1.0, 0.0, true)
	marks.arc(world.ground.spot(at), way, true, false)
	marks.dust(world.ground.spot(at), 1.0)
	marks.step(0.01)
	for f in ours + theirs:
		f.step(0.0, world.ground, world.rig.camera.position)


# --- blows ------------------------------------------------------------------

## Everybody of the other side before him and near enough is hit.
func blow(f: Fighter, reach: float, half: float, hurt: float, heavy: bool) -> void:
	var others := theirs if not f.enemy else ours
	var hit := false
	for o in others:
		if o.alive() and f.far(o) < reach + 0.25 and f.faces(o.place, half):
			strike_man(o, hurt, f, heavy)
			hit = true
			if f != hero:
				break
	marks.arc(world.ground.spot(f.place), f.way, f.swing == 2, f.swing == 1)
	if hit:
		Sound.any("tovush/qilich_zarba", 3, 0.75)
	else:
		Sound.play("tovush/qanot", 0.5, 1.9)
	if f == hero and hit and heavy:
		slow = 0.09


func strike_man(o: Fighter, hurt: float, from: Fighter, heavy: bool) -> void:
	if o.state == Fighter.DODGE:
		say("jangda.chap" if o == hero else "")
		return
	if o.spec.get("shield", false) and o.state in [Fighter.FREE, Fighter.WIND] and o.faces(from.place, 1.0):
		Sound.play("tovush/qilich_zarba_1", 0.8, 0.85)
		if not heavy: # behind such a shield only a heavy blow or one from the side is felt
			o.push = (o.place - from.place).normalized() * 1.5
			o.shown = 3.0
			return
		o.stagger(1.1, from.place, 4.0)
		o.open_for = 1.3
	if o.state == Fighter.GUARD and o.faces(from.place, 1.35):
		var just: bool = o.guard_age < 0.28
		from.stagger(1.7 if just else 0.95, o.place, 5.0)
		from.open_for = 1.7 if just else 0.95
		o.push = (o.place - from.place).normalized() * (4.5 if heavy else 2.0)
		Sound.play("tovush/qilich_zarba_1", 1.0)
		if o == hero:
			shake = 0.5
			say("jangda.qaytardi" if just else "")
		return
	if o.open_for > 0.0 and o.enemy:
		hurt *= 1.8
		o.open_for = 0.0
	wound(o, hurt, from.place, heavy)
	if from == hero:
		shake = maxf(shake, 0.6 if heavy else 0.3)


func wound(o: Fighter, hurt: float, from: Vector2, heavy: bool) -> void:
	o.hp -= hurt
	o.shown = 3.0
	marks.dust(world.ground.spot(o.place) + Vector3.UP * 1.0, 0.6 if not heavy else 0.9)
	if o == hero:
		shake = 1.0
	if o.mount and (o.hp <= 0.0 or heavy or o.hp < o.most * 0.5):
		_unhorse(o, from)
	if o.hp <= 0.0:
		_down(o)
	elif o.spec.get("heavy", false) and not heavy and o.state == Fighter.WIND:
		pass # a giant is not stopped by a light blow
	elif o != hero or heavy or o.state != Fighter.WIND:
		if o.state == Fighter.LIFT:
			o.pack = -1
		o.stagger(0.62 if heavy else 0.34, from, 5.5 if heavy else 2.6)


## A rider hits the ground, his horse runs off by itself.
func _unhorse(o: Fighter, from: Vector2) -> void:
	var horse := o.thrown(self)
	flights.let_go(horse, o.place, (o.place - from).angle())
	Sound.play("tovush/tuya_ovoz_1", 0.4, 1.9)
	if o.hp > 0.0:
		o.stagger(1.2, from, 4.0)
		o.open_for = 1.2
		say("jangda.otdan")


## What has bled makes him wild: he calls two more and strikes faster.
func _rage(o: Fighter) -> void:
	o.raged = true
	o.speed *= 1.2
	o.cool = 0.0
	if not raid:
		coming.push_front("yugurdak")
		coming.push_front("qilichboz")
		all += 2
		_wait = 0.4
	Sound.play("tovush/shox", 0.7, 0.8)
	say("jangda.gazab")


func _down(o: Fighter) -> void:
	if o.laden:
		packs[o.pack] = 0
		camels[o.pack].carry(true)
		say("jangda.qaytdi")
	o.pack = -1
	o.fall()
	if theirs.all(func(f: Fighter) -> bool: return not f.alive()) and coming.is_empty():
		slow = 0.28 # the last one falls slowly
	marks.dust(world.ground.spot(o.place) + Vector3.UP * 0.35, 1.7)
	if o.enemy:
		beaten += 1
	elif not o.led:
		fallen += 1
	elif not captains.any(func(c: Captain) -> bool: return c.man != null and not c.man.enemy and c.man.alive()):
		decide(false)


func loose(from: Fighter, at: Vector2, seconds: float, hurt: float, ours_shot: bool) -> void:
	flights.loose(world.ground.spot(from.place) + Vector3.UP * 1.45, at, seconds, hurt, ours_shot)


# --- the whole --------------------------------------------------------------

func tick(delta: float) -> void:
	if slow > 0.0:
		slow -= delta
		delta *= 0.15
	marks.step(delta)
	marks.ring.position = world.ground.spot(hero.place) + Vector3.UP * 0.06
	marks.ring.visible = hero.alive()
	_arrive(delta)
	for c in captains:
		c.lead(delta)
	for f in ours:
		if not f.led and f.alive():
			minds.guard(f)
	for f in theirs:
		if not f.led and f.alive():
			minds.bandit(f)
			if f.kind == "boshliq" and not f.raged and f.hp < f.most * 0.5:
				_rage(f)
	flights.step(delta)
	_apart(delta)
	var eye := world.rig.camera.position
	for f in ours + theirs:
		if f.state != Fighter.GONE:
			f.step(delta, world.ground, eye)
	for c in camels:
		c.step(delta, 0.0, eye.distance_to(c.position))
	shake = move_toward(shake, 0.0, delta * 3.0)
	if _after > 0.0:
		_after += delta
		if _after > 2.4 and not ended:
			ended = true
			over.emit(_won)
	elif not broken:
		_morale()
	elif not theirs.any(func(f: Fighter) -> bool: return f.alive()):
		decide(true)


## Everybody of the other side.
func against(f: Fighter) -> Array[Fighter]:
	return ours if f.enemy else theirs


## A player who is out of it for a while starts again from his own side.
func home(f: Fighter) -> void:
	f.place = middle + (Vector2.from_angle(way + randf_range(-0.6, 0.6)) * 15.0 if f.enemy else Vector2.from_angle(way + PI) * (RING + 1.0))
	f.hp = f.most
	f.begin(Fighter.FREE, 0.0)
	f.down_for = 0.0


## A few at a time, from the front first and later from the sides.
func _arrive(delta: float) -> void:
	_wait -= delta
	var there := theirs.filter(func(f: Fighter) -> bool: return f.alive()).size()
	if coming.is_empty() or broken or _after > 0.0 or _wait > 0.0 or there > int(book.together) - 2 and not raid:
		return
	var first := theirs.is_empty()
	var from: float = way + (0.0 if first else [1.2, -1.2, 0.5, -0.6, 1.5][theirs.size() % 5])
	for i in mini(int(book.wave) if not raid else coming.size(), coming.size()):
		var kind: String = coming.pop_front()
		var spec: Dictionary = book.kinds[kind]
		var model: String = _chief if kind == "boshliq" and _chief != "" else spec.models[0]
		var spot := middle + Vector2.from_angle(from + (i - 1.5) * 0.2) * (16.5 + i % 2)
		if raid:
			spot = middle + Vector2.from_angle(way) * (2.0 + 1.4 * (i % 3)) + Vector2.from_angle(way + PI / 2.0) * (i - coming.size() / 2.0) * 1.5
		var f := _join(kind, spec, model, true, spot)
		f.cool = randf_range(0.6, 1.6)
	_wait = 7.0
	if not first:
		say("jangda.yana")
		Sound.play("tovush/shox", 0.6)


## When most of them lie, or the chief does, the others have had enough.
func _morale() -> void:
	var left := coming.size()
	var chief_down := false
	for f in theirs:
		left += 1 if f.alive() else 0
		chief_down = chief_down or f.kind == "boshliq" and f.state == Fighter.DOWN
	if left > 0 and float(left) / all > book.rout and not (chief_down and float(left) / all < 0.6):
		return
	broken = true
	coming.clear()
	for f in theirs:
		if f.alive():
			f.fleeing = true
			f.target = null
			if f.state == Fighter.LIFT:
				f.begin(Fighter.FREE, 0.0)
	say("jangda.qochdi")


func decide(won: bool) -> void:
	if _after > 0.0:
		return
	_won = won
	_after = 0.001
	if not won:
		say("jangda.yiqilding")


## What was carried off, 0..1 of the load. Whoever stands when it is lost takes
## a bale more.
func lost() -> float:
	if packs.is_empty():
		return 0.0
	var gone := packs.filter(func(p: int) -> bool: return p == 2 or p == 1 and not _won).size()
	if not _won:
		var standing := coming.size() + theirs.filter(func(f: Fighter) -> bool: return f.alive() and not f.laden).size()
		gone += maxi(1, ceili(standing * 0.5))
	return minf(float(gone) / packs.size(), k.world.bandits.lost_most)


func camel_at(i: int) -> Vector2:
	if mode == "qala": # boards of the gate, side by side
		return middle + Vector2.from_angle(way) * -1.2 + Vector2.from_angle(way + PI / 2.0) * (i - 2.0) * 1.0
	return Vector2(camels[i].position.x, -camels[i].position.z)


func _apart(delta: float) -> void:
	var men := (ours + theirs).filter(func(f: Fighter) -> bool: return f.alive())
	for i in men.size():
		var a: Fighter = men[i]
		for j in range(i + 1, men.size()):
			var b: Fighter = men[j]
			var gap := a.place - b.place
			var near := gap.length()
			if near < CROWD:
				var shove := (gap / near if near > 0.01 else Vector2.RIGHT) * (CROWD - near) * 0.5
				a.place += shove
				b.place -= shove
		for c in camels.size():
			var gap := a.place - camel_at(c)
			if gap.length() < 1.35:
				a.place = camel_at(c) + (gap.normalized() if gap.length() > 0.01 else Vector2.RIGHT) * 1.35
	for c in captains:
		var most := EDGE - 4.0 if c.man != null and not c.man.enemy else EDGE + 1.0
		if c.man != null and c.man.place.distance_to(middle) > most:
			c.man.place = middle + (c.man.place - middle).limit_length(most)
	if mode == "qala": # nobody walks through the wall
		for f: Fighter in men:
			var deep := (f.place - middle).dot(Vector2.from_angle(way))
			if deep < -0.6:
				f.place += Vector2.from_angle(way) * (-0.6 - deep)


func say(key: String) -> void:
	if key != "" and word.is_valid():
		word.call(key)
