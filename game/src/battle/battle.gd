class_name Battle
extends Node3D
## A battle that is fought, not thrown. The camels kneel in a ring with their
## bales, the guards stand round them, the player is the leader. Bandits want
## the bales: one who reaches a camel needs a few seconds to untie one and then
## runs for it. Struck down on the way he drops it and it comes back.
##
## In a raid it is the other way round: the chest is theirs, nobody steals.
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
var hero: Fighter
var ours: Array[Fighter] = []
var theirs: Array[Fighter] = []
var coming: Array[String] = []
var camels: Array[Camel] = []
var packs: Array[int] = [] # 0 on the camel, 1 on somebody's back, 2 lost
var stick := Vector2.ZERO # on the map, 0..1
var shield := false
var arrows := 0
var raid := false
var all := 0
var beaten := 0
var fallen := 0 # guards
var broken := false # they run
var ended := false
var minds := Minds.new(self) # what the others want
var captain := Captain.new(self) # what the leader is told to do
var word := Callable() # says(key) for the window, may be missing
var shake := 0.0
var marks := Marks.new()
var slow := 0.0 # a heavy blow holds the time for a moment
var _after := 0.0 # seconds since it was decided
var _won := false
var _chief := "" # his model
var heavier := 1.0 # they are more than one sees
var _wait := 1.6 # until the next of them come
var _shots: Array = [] # [from, to, seconds left, seconds in all, hurt, aimed at an enemy?, node]


func _init(owner_game: Game, size: int, chief: String, camp := Vector2.INF, other: Karvon = null) -> void:
	game = owner_game
	world = game.world
	k = game.k if other == null else other
	book = JSON.parse_string(FileAccess.get_file_as_string("res://data/jang.json"))
	raid = camp != Vector2.INF
	middle = camp if raid else _field()
	way = (camp - world.rider.place).angle() if raid else world.rider.heading
	all = mini(size, int(book.most))
	for i in all:
		coming.append(book.march[i % book.march.size()])
	if chief != "":
		coming[0] = "boshliq"
	_chief = chief
	heavier = pow(float(size) / all, 0.7) * (1.0 + book.title_hp * k.title)
	arrows = int(book.hero.arrows[int(k.arms.get("kamon", 0))])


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
	var n := 0 if raid else clampi(k.camels, 2, int(book.packs))
	for i in n:
		var a := TAU * (i + 0.5) / n
		var c := Camel.new(["oqbosh", "toq", "oddiy", "toq", "oddiy"][i], false)
		c.position = world.ground.spot(middle + Vector2.from_angle(way + a) * RING)
		c.rotation.y = way + a + PI / 2.0 - PI / 2.0
		c.resting = true
		add_child(c)
		c.carry(k.cargo_value() > 0.0 or not k.freight.is_empty())
		c.step(0.0, 0.0, 10.0)
		c.player.play("yotish")
		c._clip = "yotish"
		camels.append(c)
		packs.append(0)
	hero = _join("hero", book.hero, "karvonboshi", false, middle + Vector2.from_angle(way) * (RING + 2.6 if not raid else -9.0))
	var helpers: Array[String] = []
	if k.flags.get("bahrom") and k.guards > 0:
		helpers.append("bahrom")
	var men := maxi(0, k.guards - helpers.size())
	var stand := mini(men, int(book.ours_most) - helpers.size())
	for i in stand:
		helpers.append("qoriqchi")
	for i in helpers.size():
		var spec: Dictionary = book.kinds[helpers[i]]
		var a := way + (1.0 if i % 2 else -1.0) * (0.75 + 0.62 * (i / 2))
		var at := middle + (Vector2.from_angle(a) * (RING + 2.0) if not raid else Vector2.from_angle(way) * -10.5 + Vector2.from_angle(way + PI / 2.0) * (i - helpers.size() / 2.0) * 1.7)
		var man := _join(helpers[i], spec, spec.models[i % spec.models.size()], false, at)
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
	add_child(f.body)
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
	if o.hp <= 0.0:
		_down(o)
	elif o.spec.get("heavy", false) and not heavy and o.state == Fighter.WIND:
		pass # a giant is not stopped by a light blow
	elif o != hero or heavy or o.state != Fighter.WIND:
		if o.state == Fighter.LIFT:
			o.pack = -1
		o.stagger(0.62 if heavy else 0.34, from, 5.5 if heavy else 2.6)


func _down(o: Fighter) -> void:
	if o.laden:
		packs[o.pack] = 0
		camels[o.pack].carry(true)
		say("jangda.qaytdi")
	o.pack = -1
	o.fall()
	marks.dust(world.ground.spot(o.place) + Vector3.UP * 0.35, 1.7)
	if o.enemy:
		beaten += 1
	elif o != hero:
		fallen += 1
	else:
		decide(false)


func loose(from: Fighter, at: Vector2, seconds: float, hurt: float, ours_shot: bool) -> void:
	var m := Scenery._model("oq_q")
	add_child(m)
	var a := world.ground.spot(from.place) + Vector3.UP * 1.45
	var b := world.ground.spot(at) + Vector3.UP * 1.15
	m.position = a
	m.look_at_from_position(a, b, Vector3.UP if absf((b - a).normalized().y) < 0.98 else Vector3.RIGHT)
	m.rotate_object_local(Vector3.RIGHT, -PI / 2.0)
	_shots.append([a, b, seconds, seconds, hurt, ours_shot, m, at])
	Sound.play("tovush/qanot", 0.8, 1.6)


func _fly(delta: float) -> void:
	for s: Array in _shots.duplicate():
		s[2] -= delta
		s[6].position = (s[0] as Vector3).lerp(s[1], 1.0 - maxf(0.0, s[2]) / s[3])
		if s[2] > 0.0:
			continue
		_shots.erase(s)
		s[6].queue_free()
		for o: Fighter in (theirs if s[5] else ours):
			if o.alive() and o.place.distance_to(s[7]) < 1.05:
				var from := Vector2(s[0].x, -s[0].z)
				if o.state == Fighter.GUARD and o.faces(from, 1.3):
					Sound.play("tovush/qilich_zarba_2", 0.7, 1.4)
					shake = 0.3
				else:
					wound(o, s[4], from, false)
				break


# --- the whole --------------------------------------------------------------

func tick(delta: float) -> void:
	if slow > 0.0:
		slow -= delta
		delta *= 0.15
	marks.step(delta)
	marks.ring.position = world.ground.spot(hero.place) + Vector3.UP * 0.06
	marks.ring.visible = hero.alive()
	_arrive(delta)
	captain.lead(delta)
	for f in ours:
		if f != hero and f.alive():
			minds.guard(f)
	for f in theirs:
		if f.alive():
			minds.bandit(f)
	_fly(delta)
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
	if hero.place.distance_to(middle) > EDGE - 4.0:
		hero.place = middle + (hero.place - middle).limit_length(EDGE - 4.0)


func say(key: String) -> void:
	if key != "" and word.is_valid():
		word.call(key)
