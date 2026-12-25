class_name Echo
extends RefCounted
## A guest's picture of an Arena: what the host has written is shown between
## one letter and the next, and his own man follows his thumb at once.

const FASTEST := 12.0 # metres a second: a leap aside, a horse at full run

var a: Arena
var seen := {} # number -> {place, going, age, way}, what the host has written last


func _init(arena: Arena) -> void:
	a = arena


## How fast he goes between two letters. Letters that were held up come all at
## once, so the time between them is never taken for less than it was written in.
static func pace(from: Vector2, to: Vector2, age: float) -> Vector2:
	return ((to - from) / clampf(age, 1.0 / Arena.RATE, 0.5)).limit_length(FASTEST)


## How far his own thumb is believed when the host has been silent for so long:
## fully for a third of a second, then he slows down and waits.
static func trust(age: float) -> float:
	return clampf(1.8 - age * 2.4, 0.0, 1.0)


func hear(e: Array) -> void:
	match str(e[0]):
		"k":
			if e.size() == 6 and a.book.kinds.has(e[2]) and not a.known.has(int(e[1])):
				var f := a.guest_joins(e[2], a.book.kinds[e[2]], str(e[3]), bool(e[4]), e[5])
				f.number = int(e[1])
				a.known[f.number] = f
		"o":
			if a.known.has(int(e[1])):
				a._forget(a.known[int(e[1])])
		"w":
			a.wave = int(e[1])
			if a.wave > 0:
				Sound.play("tovush/shox", 0.6)
		"g":
			a.say(str(e[1]))
		"t":
			a.flights.loose(a.world.ground.spot(e[1]) + Vector3.UP * 1.45, e[2], float(e[3]), 0.0, bool(e[4]))


func read(bytes: PackedByteArray) -> void:
	if bytes.size() < 10 or bytes.size() != 10 + bytes[9] * Arena.BYTES:
		return
	a.clock = bytes.decode_u16(0) / 10.0
	a.wave = bytes[2]
	for i in a.packs.size():
		if a.packs[i] != bytes[4 + i]:
			a.packs[i] = bytes[4 + i]
			a.camels[i].carry(a.packs[i] == 0)
	var at := 10
	for i in bytes[9]:
		var f: Fighter = a.known.get(int(bytes[at]))
		if f:
			_take(f, bytes, at)
		at += Arena.BYTES


func _take(f: Fighter, bytes: PackedByteArray, at: int) -> void:
	var place := a.middle + Vector2(bytes.decode_s16(at + 1), bytes.decode_s16(at + 3)) / 100.0
	var before: Dictionary = seen.get(f.number, {})
	var going := Vector2.ZERO
	if not before.is_empty():
		going = pace(before.place, place, before.age)
	seen[f.number] = {"place": place, "going": going, "age": 0.0, "way": bytes[at + 5] / 255.0 * TAU}
	if before.is_empty() or place.distance_to(f.place) > 6.0:
		f.place = place
	var state: int = bytes[at + 6] & 15
	var swing: int = (bytes[at + 6] >> 4) & 3
	var clock_ := bytes[at + 7] / 50.0
	var hp := bytes[at + 8] / 255.0 * f.most
	f.target = a.known.get(int(bytes[at + 9]))
	if f.led:
		a.hands[a._owner(f)].arrows = bytes[at + 10]
	if hp < f.hp - 0.5:
		f.shown = 3.0
		a.marks.dust(a.world.ground.spot(f.place) + Vector3.UP, 0.7)
		Sound.any("tovush/qilich_zarba", 3, 0.6)
		if f == a.hero:
			a.shake = 1.0
	f.hp = hp
	if f.laden != (bytes[at + 6] & 64 > 0):
		if f.laden:
			f.unload()
		else:
			f.shoulder()
	if f.mount and bytes[at + 6] & 128 == 0:
		a.flights.let_go(f.thrown(a), f.place, f.way)
	if state != f.state or state == Fighter.WIND and swing != f.swing:
		_change(f, state, swing, clock_)


func _change(f: Fighter, state: int, swing: int, seconds: float) -> void:
	var ahead := f.place + Vector2.from_angle(seen[f.number].way)
	if f.state == Fighter.WIND and state == Fighter.REST:
		a.marks.arc(a.world.ground.spot(f.place), f.way, f.swing == 2, f.swing == 1)
	if f.state >= Fighter.DOWN and state < Fighter.DOWN:
		f.down_for = 0.0
		f.node().visible = true
		f.body._clip = ""
	match state:
		Fighter.WIND: f.swing_at(ahead, maxf(seconds, 0.05), swing)
		Fighter.DRAW: f.draw_bow(ahead, maxf(seconds, 0.1))
		Fighter.STAGGER: f.stagger(seconds, ahead, 0.0)
		Fighter.DODGE: f.leap(Vector2.ZERO, seconds)
		Fighter.DOWN: f.fall()
		Fighter.GONE:
			f.state = state
			f.node().visible = false
		_:
			f.begin(state, seconds)
			f._arm(false)


func show(delta: float) -> void:
	a.marks.step(delta)
	a.marks.ring.position = a.world.ground.spot(a.hero.place) + Vector3.UP * 0.06
	a.marks.ring.visible = a.hero.alive()
	a.flights.step(delta)
	var eye := a.world.rig.camera.position
	for f: Fighter in a.ours + a.theirs:
		var s: Dictionary = seen.get(f.number, {})
		if s.is_empty() or f.state == Fighter.GONE:
			continue
		s.age += delta
		var mine := f == a.hero
		f.push = Vector2.ZERO
		if mine and f.ready():
			f.going = a.captain.stick * trust(s.age) # his own thumb is not made to wait for the wire
		else:
			f.going = s.going / maxf(0.1, f.speed)
		var aim: Vector2 = s.place + s.going * minf(s.age, 0.15)
		f.step(delta, a.world.ground, eye)
		f.place = f.place.lerp(aim, 1.0 - exp((-3.5 if mine and f.ready() else -12.0) * delta))
		if not mine or not f.ready():
			f.way = lerp_angle(f.way, s.way, 1.0 - exp(-12.0 * delta))
	for c in a.camels:
		c.step(delta, 0.0, eye.distance_to(c.position))
	a.shake = move_toward(a.shake, 0.0, delta * 3.0)
