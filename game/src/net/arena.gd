class_name Arena
extends Battle
## A battle of several players. One telephone (the host) counts everything;
## the others show what he writes to them and send back their fingers.
##
## "himoya": wave after wave against the caravan, everybody on one side.
## "talon": two sides, five bales, three minutes; who falls is back in a moment.
## `spec`: {mode, middle, way, slots: [{id, name, side, face}], seed, round}

signal tells(event: Array) # to be written to the guests, for certain

const RATE := 15.0 # letters a second
const BYTES := 11 # for one man

var spec: Dictionary
var rules: Dictionary
var ghost := false # we are a guest
var my := 1
var versus := false
var men := {} # player id -> Fighter
var hands := {} # player id -> Captain
var known := {} # number -> Fighter
var wave := 0
var clock := 0.0 # seconds left, or since the beginning
var _next := 1
var _back := {} # Fighter -> seconds until he is up again
var _rest := 1.5 # before the next wave
var echo: Echo # what a guest sees of it


func _init(owner_game: Game, what: Dictionary, mine: int, guest: bool) -> void:
	spec = what
	my = mine
	ghost = guest
	if guest:
		echo = Echo.new(self)
	rules = Party.rules()
	var k_ := Karvon.new(owner_game.data, int(what.seed))
	k_.camels = 5
	k_.guards = 0
	k_.title = 0
	k_.cargo.ipak = 20
	for kind: String in rules.arms:
		k_.arms[kind] = int(rules.arms[kind])
	super(owner_game, 1, "qora_bori", what.middle, k_, "himoya")
	versus = what.mode == "talon"
	way = what.way
	coming.clear()
	all = 0
	heavier = 1.0
	_wait = 0.0
	clock = float(rules.talon.seconds) if versus else 0.0


func _line_up() -> void:
	var count := [0, 0]
	for s: Dictionary in spec.slots:
		var side := int(s.side) if versus else 0
		var f := _join("hero", book.hero, s.face, side == 1, _stand(side, count[side], 4))
		count[side] += 1
		f.name = s.name
		f.led = true
		men[int(s.id)] = f
		var c := Captain.new(self) if not ghost or int(s.id) != my else FarCaptain.new(self)
		c.take(f)
		c.arrows = int(book.hero.arrows[1])
		hands[int(s.id)] = c
	captains.assign(hands.values())
	hero = men[my]
	captain = hands[my]
	if ghost:
		return
	if versus:
		var team := maxi(int(rules.talon.team), maxi(count[0], count[1]))
		for side in 2:
			for i in range(count[side], team):
				_helper(rules.talon.bots[side][i % 4], side, i)
	else:
		for i in int(rules.himoya.helpers[clampi(count[0] - 1, 0, 3)]):
			_helper("qoriqchi", 0, count[0] + i)


func _stand(side: int, i: int, of: int) -> Vector2:
	if side == 1:
		return middle + Vector2.from_angle(way + (i - of / 2.0) * 0.22) * 16.0
	return middle + Vector2.from_angle(way + (i - (of - 1) / 2.0) * 0.8) * (RING + 2.4)


func _helper(kind: String, side: int, i: int) -> void:
	var s: Dictionary = book.kinds[kind]
	_join(kind, s, s.models[i % s.models.size()], side == 1, _stand(side, i, 4))


func _join(kind: String, numbers: Dictionary, model: String, foe: bool, at: Vector2) -> Fighter:
	var f := super(kind, numbers, model, foe, at)
	if ghost and kind != "hero":
		return f # its number comes with the letter, see hear()
	f.number = _next # the players are the first on both sides of the wire
	_next += 1
	known[f.number] = f
	if kind != "hero":
		tells.emit(["k", f.number, kind, model, foe, at])
	return f


# --- the host counts ------------------------------------------------------------

func tick(delta: float) -> void:
	if ghost:
		echo.show(delta)
		return
	super(delta)
	if _after > 0.0:
		return
	if versus:
		clock -= delta
		_come_back(delta)
		if clock <= 0.0 or packs.all(func(p: int) -> bool: return p == 2):
			decide(true)
	else:
		clock += delta
		if packs.all(func(p: int) -> bool: return p == 2):
			decide(false)
	_bury()


func stolen() -> int:
	return packs.count(2)


## Nobody loses heart here.
func _morale() -> void:
	pass


## Who lies is up again after a moment, on his own side.
func _come_back(delta: float) -> void:
	for f: Fighter in ours + theirs:
		if f.state >= Fighter.DOWN and not _back.has(f):
			_back[f] = float(rules.talon.back[1 if f.enemy else 0])
	for f: Fighter in _back.keys():
		_back[f] -= delta
		if _back[f] <= 0.0:
			_back.erase(f)
			_rise(f)


func _rise(f: Fighter) -> void:
	home(f)
	f.pack = -1
	f.target = null
	f.node().visible = true
	f.body._clip = ""


## Wave after wave: when the last one lies, all may breathe and the next is made.
func _arrive(delta: float) -> void:
	if versus:
		return
	if coming.is_empty() and not theirs.any(func(f: Fighter) -> bool: return f.alive()):
		_rest -= delta
		if _rest <= 0.0:
			_next_wave()
	super(delta)


func _next_wave() -> void:
	var h: Dictionary = rules.himoya
	wave += 1
	_rest = float(h.rest)
	var players: int = spec.slots.size()
	var size := mini(int(h.most), roundi((float(h.size[0]) + float(h.size[1]) * wave) * (1.0 + float(h.more) * (players - 1))))
	var kinds: Array = h.kinds[mini(wave - 1, h.kinds.size() - 1) if wave < 4 else 3]
	for i in size:
		coming.append(kinds[(i + wave) % kinds.size()])
	if wave % int(h.chief_every) == 0:
		coming[0] = "boshliq"
	heavier = 1.0 + float(h.heavier) * (wave - 1)
	all = size
	_wait = 0.0
	if wave > 1:
		for f in ours:
			if not f.alive():
				_rise(f)
				f.hp = f.most * 0.6
			else:
				f.hp = minf(f.most, f.hp + f.most * float(h.heal))
		for c: Captain in hands.values():
			c.arrows += 4
	tells.emit(["w", wave])
	say("jangda.yana")
	Sound.play("tovush/shox", 0.6)


## A player who falls is out until the wave is over; the last one ends it.
func _down(o: Fighter) -> void:
	if o.laden:
		packs[o.pack] = 0
		camels[o.pack].carry(true)
		say("jangda.qaytdi")
	o.pack = -1
	o.fall()
	marks.dust(world.ground.spot(o.place) + Vector3.UP * 0.35, 1.7)
	beaten += int(o.enemy)
	if not versus and not o.enemy and not men.values().any(func(f: Fighter) -> bool: return f.alive()):
		decide(false)


## The fallen of old waves are carried away.
func _bury() -> void:
	if versus:
		return
	for f: Fighter in theirs.duplicate():
		if f.state == Fighter.GONE or f.state == Fighter.DOWN and f.down_for > 6.0:
			_forget(f)
			tells.emit(["o", f.number])


func _forget(f: Fighter) -> void:
	theirs.erase(f)
	ours.erase(f)
	known.erase(f.number)
	if echo:
		echo.seen.erase(f.number)
	for o in ours + theirs:
		if o.target == f:
			o.target = null
	f.node().queue_free()


func say(key: String) -> void:
	super(key)
	if key != "" and not ghost:
		tells.emit(["g", key])


func loose(from: Fighter, at: Vector2, seconds: float, hurt: float, ours_shot: bool) -> void:
	super(from, at, seconds, hurt, ours_shot)
	if not ghost:
		tells.emit(["t", from.place, at, seconds, ours_shot])


func wound(o: Fighter, hurt: float, from: Vector2, heavy: bool) -> void:
	if not ghost:
		super(o, hurt, from, heavy)


## The fingers of a guest: stick, shield, and how often he has pressed each button.
func fingers(id: int, bytes: PackedByteArray) -> void:
	var c: Captain = hands.get(id)
	if c == null or bytes.size() != 6:
		return
	c.stick = (Vector2(bytes.decode_s8(0), bytes.decode_s8(1)) / 100.0).limit_length(1.0)
	c.shield = bytes[2] > 0
	var before: Array = c.pressed
	c.pressed = [bytes[3], bytes[4], bytes[5]]
	if before.is_empty():
		return
	if before[0] != bytes[3]:
		c.strike()
	if before[1] != bytes[4]:
		c.shoot()
	if before[2] != bytes[5]:
		c.dodge()


## He is gone: the guards' own wits lead his man from now on.
func abandon(id: int) -> void:
	if men.has(id):
		men[id].led = false
		captains.erase(hands[id])
		if men[id].alive():
			men[id].begin(Fighter.FREE, 0.0)


func read(bytes: PackedByteArray) -> void:
	if echo:
		echo.read(bytes)


func hear(event: Array) -> void:
	if echo:
		echo.hear(event)


## One of the others appears on a guest's telephone.
func guest_joins(kind: String, numbers: Dictionary, model: String, foe: bool, at: Vector2) -> Fighter:
	return super._join(kind, numbers, model, foe, at)


func welcome(id: int) -> void:
	if men.has(id):
		men[id].led = true
		hands[id].pressed = []
		if not hands[id] in captains:
			captains.append(hands[id])


# --- letters -----------------------------------------------------------------------

func letter() -> PackedByteArray:
	var all_: Array = ours + theirs
	var out := PackedByteArray()
	out.resize(10 + all_.size() * BYTES)
	out.encode_u16(0, clampi(roundi(maxf(clock, 0.0) * 10.0), 0, 65535))
	out[2] = wave
	out[3] = 0
	for i in packs.size():
		out[4 + i] = packs[i]
	out[9] = all_.size()
	var at := 10
	for f: Fighter in all_:
		var p := (f.place - middle) * 100.0
		out[at] = f.number
		out.encode_s16(at + 1, clampi(roundi(p.x), -32000, 32000))
		out.encode_s16(at + 3, clampi(roundi(p.y), -32000, 32000))
		out[at + 5] = roundi(fposmod(f.way, TAU) / TAU * 255.0)
		out[at + 6] = f.state | (f.swing << 4) | (64 if f.laden else 0) | (128 if f.mount else 0)
		out[at + 7] = clampi(roundi(maxf(f.clock, 0.0) * 50.0), 0, 255)
		out[at + 8] = clampi(ceili(maxf(f.hp, 0.0) / f.most * 255.0), 0, 255)
		out[at + 9] = f.target.number if f.target else 0
		out[at + 10] = clampi(hands[_owner(f)].arrows, 0, 255) if f.led else 0
		at += BYTES
	return out


func _owner(f: Fighter) -> int:
	for id: int in men:
		if men[id] == f:
			return id
	return my


## Everything a guest has to know who comes in the middle of it.
func roll() -> Array:
	var list := []
	for f: Fighter in ours + theirs:
		if f.kind != "hero":
			list.append(["k", f.number, f.kind, f.body.model, f.enemy, f.place])
	list.append(["w", wave])
	return list


# --- coming and going ----------------------------------------------------------------

## The land is made ready and the men stand on it.
func enter() -> void:
	world.stage.clear()
	world.put(spec.middle, way)
	world.caravan.visible = false
	world.rider.visible = false
	world.timeless = true
	world.show_hour(float(spec.hour))
	world.add_child(self)
	Sound.play("tovush/shox")


func go() -> void:
	world.caravan.visible = true
	world.rider.visible = true
	world.timeless = false
	world.show_hour(-1.0)


func result() -> Dictionary:
	return {"mode": spec.mode, "stolen": stolen(), "left": maxf(0.0, clock), "wave": wave, "seconds": clock, "beaten": beaten}


## A player has come back with another number.
func renumber(old: int, new: int) -> void:
	men[new] = men[old]
	hands[new] = hands[old]
	men.erase(old)
	hands.erase(old)
