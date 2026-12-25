class_name Captain
extends RefCounted
## The player's own man: turns the stick and the three buttons into steps,
## blows, a raised shield and arrows. Helps a thumb that is not exact: aims at
## the one who is meant and steps up to him.

var b: Battle
var man: Fighter
var stick := Vector2.ZERO # on the map, 0..1
var shield := false
var arrows := 0
var pressed: Array = [] # how often each button, counted by a guest
var spec: Dictionary
var _combo := 0
var _combo_left := 0.0
var _asked := 0.0 # a blow asked for a moment too early is not forgotten


var _roll := 0.0 # seconds until he may leap aside again


func _init(battle: Battle) -> void:
	b = battle


## Where he is told to go, and where he goes when nobody tells him anything.
func take(whom: Fighter) -> void:
	spec = b.book.hero
	man = whom
	man.led = true
	arrows = int(spec.arrows[int(b.k.arms.get("kamon", 0))]) if not man.enemy else int(spec.arrows[1])


func strike() -> void:
	_asked = 0.25


## A leap aside or back: for a moment no blade finds him.
func dodge() -> void:
	if _roll > 0.0 or b.ended or not man.state in [Fighter.FREE, Fighter.GUARD, Fighter.REST, Fighter.WIND] or man.laden:
		return
	_roll = float(spec.dodge[1])
	var to := stick.normalized() if stick.length() > 0.2 else -Vector2.from_angle(man.way)
	man.leap(to, float(spec.dodge[0]))
	Sound.play("tovush/qadam_qum_%d" % randi_range(1, 6), 0.8, 1.3)


func shoot() -> void:
	if arrows < 1 or not man.ready() or b.ended:
		return
	var at := _aim(spec.range, 1.9)
	if at == null:
		return
	arrows -= 1
	man.target = at
	man.draw_bow(at.place, spec.draw)


## The one he means: near and in front of him counts most, thieves a little more.
func _aim(reach: float, half: float) -> Fighter:
	var best: Fighter
	var least := INF
	var nose := man.way if stick.length() < 0.2 else stick.angle()
	for f in b.against(man):
		if not f.alive() or f.far(man) > reach:
			continue
		var off := absf(angle_difference(nose, (f.place - man.place).angle()))
		if off > half:
			continue
		var cost := f.far(man) * (1.0 + off) - (1.5 if f.laden or f.state == Fighter.LIFT else 0.0)
		if cost < least:
			least = cost
			best = f
	return best


func lead(delta: float) -> void:
	if not man.alive():
		return
	_combo_left -= delta
	_roll -= delta
	_asked -= delta
	man.going = stick
	if man.state == Fighter.WIND and man.clock <= 0.0:
		b.blow(man, spec.reach, 1.15, man.hurt * float(spec.combo[man.swing][2]), man.swing == 2)
		man.begin(Fighter.REST, spec.combo[man.swing][1])
		_combo = (man.swing + 1) % 3
		_combo_left = 0.75
	elif man.state == Fighter.DRAW and man.clock <= 0.0:
		var hit := man.target if man.target != null and man.target.alive() else null
		if hit:
			b.loose(man, hit.place + hit.going * hit.speed * 0.2, 0.2, spec.arrow_hurt * (1.0 + 0.2 * int(b.k.arms.get("kamon", 0))), not man.enemy)
		man.target = null
		man.begin(Fighter.REST, 0.22)
	elif man.state == Fighter.LIFT and man.clock <= 0.0:
		b.minds.lifted(man)
	elif man.state == Fighter.LIFT and stick.length() > 0.4: # thinks better of it
		man.pack = -1
		man.begin(Fighter.FREE, 0.0)
	elif man.state in [Fighter.REST, Fighter.STAGGER, Fighter.DODGE] and man.clock <= 0.0:
		man._arm(false)
		man.begin(Fighter.FREE, 0.0)
	if man.state == Fighter.REST and _asked > 0.0 and man.clock < 0.08:
		man.begin(Fighter.FREE, 0.0)
	if man.enemy and man.state == Fighter.FREE:
		_bale()
	if man.ready():
		if _asked > 0.0 and not man.laden:
			_asked = 0.0
			var blow := _combo if _combo_left > 0.0 else 0
			var at := _aim(4.2, 2.0)
			var toward := at.place if at else man.place + Vector2.from_angle(man.way)
			man.swing_at(toward, spec.combo[blow][0], blow)
			if at: # a step closer, as far as the blade does not reach
				man.push = (toward - man.place).normalized() * clampf((man.far(at) - 1.45) * 5.2, 0.0, 9.0)
		elif shield and man.state != Fighter.GUARD:
			man.begin(Fighter.GUARD, 0.0)
			man.guard_age = 0.0
		elif not shield and man.state == Fighter.GUARD:
			man.begin(Fighter.FREE, 0.0)
	if man.state == Fighter.GUARD: # the shield turns to whoever is about to strike
		var threat := _threat()
		if threat:
			man.way = lerp_angle(man.way, (threat.place - man.place).angle(), 1.0 - exp(-14.0 * delta))
		elif stick.length() > 0.3:
			man.way = lerp_angle(man.way, stick.angle(), 1.0 - exp(-8.0 * delta))


## A robber who stands still by a camel unties a bale; with it he runs for the edge.
func _bale() -> void:
	if man.laden:
		b.minds.away(man)
	elif stick.length() < 0.15 and b.minds.near_bale(man):
		man.look(b.camel_at(man.pack))
		man.begin(Fighter.LIFT, b.book.steal * 0.75)


func _threat() -> Fighter:
	var best: Fighter
	for f in b.against(man):
		if f.alive() and f.target == man and f.state in [Fighter.WIND, Fighter.DRAW] and (best == null or f.clock < best.clock):
			best = f
	return best
