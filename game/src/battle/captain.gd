class_name Captain
extends RefCounted
## The player's own man: turns the stick and the three buttons into steps,
## blows, a raised shield and arrows. Helps a thumb that is not exact: aims at
## the one who is meant and steps up to him.

var b: Battle
var _combo := 0
var _combo_left := 0.0
var _asked := 0.0 # a blow asked for a moment too early is not forgotten


func _init(battle: Battle) -> void:
	b = battle


func strike() -> void:
	_asked = 0.25


func shoot() -> void:
	if b.arrows < 1 or not b.hero.ready() or b.ended:
		return
	var at := _aim(b.book.hero.range, 1.9)
	if at == null:
		return
	b.arrows -= 1
	b.hero.target = at
	b.hero.draw_bow(at.place, b.book.hero.draw)


## The one he means: near and in front of him counts most, thieves a little more.
func _aim(reach: float, half: float) -> Fighter:
	var best: Fighter
	var least := INF
	var nose := b.hero.way if b.stick.length() < 0.2 else b.stick.angle()
	for f in b.theirs:
		if not f.alive() or f.far(b.hero) > reach:
			continue
		var off := absf(angle_difference(nose, (f.place - b.hero.place).angle()))
		if off > half:
			continue
		var cost := f.far(b.hero) * (1.0 + off) - (1.5 if f.laden or f.state == Fighter.LIFT else 0.0)
		if cost < least:
			least = cost
			best = f
	return best


func lead(delta: float) -> void:
	_combo_left -= delta
	_asked -= delta
	b.hero.going = b.stick
	if b.hero.state == Fighter.WIND and b.hero.clock <= 0.0:
		b.blow(b.hero, b.book.hero.reach, 1.15, b.hero.hurt * float(b.book.hero.combo[b.hero.swing][2]), b.hero.swing == 2)
		b.hero.begin(Fighter.REST, b.book.hero.combo[b.hero.swing][1])
		_combo = (b.hero.swing + 1) % 3
		_combo_left = 0.75
	elif b.hero.state == Fighter.DRAW and b.hero.clock <= 0.0:
		var hit := b.hero.target if b.hero.target != null and b.hero.target.alive() else null
		if hit:
			b.loose(b.hero, hit.place + hit.going * hit.speed * 0.2, 0.2, b.book.hero.arrow_hurt * (1.0 + 0.2 * int(b.k.arms.get("kamon", 0))), true)
		b.hero.target = null
		b.hero.begin(Fighter.REST, 0.22)
	elif b.hero.state in [Fighter.REST, Fighter.STAGGER] and b.hero.clock <= 0.0:
		b.hero._arm(false)
		b.hero.begin(Fighter.FREE, 0.0)
	if b.hero.state == Fighter.REST and _asked > 0.0 and b.hero.clock < 0.08:
		b.hero.begin(Fighter.FREE, 0.0)
	if b.hero.ready():
		if _asked > 0.0:
			_asked = 0.0
			var blow := _combo if _combo_left > 0.0 else 0
			var at := _aim(4.2, 2.0)
			var toward := at.place if at else b.hero.place + Vector2.from_angle(b.hero.way)
			b.hero.swing_at(toward, b.book.hero.combo[blow][0], blow)
			if at: # a step closer, as far as the blade does not reach
				b.hero.push = (toward - b.hero.place).normalized() * clampf((b.hero.far(at) - 1.45) * 5.2, 0.0, 9.0)
		elif b.shield and b.hero.state != Fighter.GUARD:
			b.hero.begin(Fighter.GUARD, 0.0)
			b.hero.guard_age = 0.0
		elif not b.shield and b.hero.state == Fighter.GUARD:
			b.hero.begin(Fighter.FREE, 0.0)
	if b.hero.state == Fighter.GUARD: # the b.shield turns to whoever is about to strike
		var threat := _threat()
		if threat:
			b.hero.way = lerp_angle(b.hero.way, (threat.place - b.hero.place).angle(), 1.0 - exp(-14.0 * delta))
		elif b.stick.length() > 0.3:
			b.hero.way = lerp_angle(b.hero.way, b.stick.angle(), 1.0 - exp(-8.0 * delta))


func _threat() -> Fighter:
	var best: Fighter
	for f in b.theirs:
		if f.alive() and f.target == b.hero and f.state in [Fighter.WIND, Fighter.DRAW] and (best == null or f.clock < best.clock):
			best = f
	return best
