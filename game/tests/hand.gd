extends RefCounted
## A hand that leads a battle, for the tests. How well: 0 stands and looks,
## 1 only runs and strikes, 2 also lifts the shield and shoots.


static func lead(b: Battle, skill: int, delta: float) -> void:
	b.stick = Vector2.ZERO
	b.shield = false
	if skill == 0 or b.hero == null or not b.hero.alive():
		return
	var h := b.hero
	var goal: Fighter
	var least := INF
	for f in b.theirs:
		if not f.alive():
			continue
		var cost := f.far(h) - (6.0 if f.laden else (4.0 if f.state == Fighter.LIFT else 0.0))
		if cost < least:
			least = cost
			goal = f
	if skill == 2:
		for f in b.theirs:
			if f.alive() and f.target == h and (f.state == Fighter.WIND and f.far(h) < 3.0 or f.state == Fighter.DRAW) and f.clock < 0.32:
				b.shield = true
	if goal == null:
		return
	var gap := goal.place - h.place
	if gap.length() > 1.6:
		b.stick = gap.normalized()
	if b.shield:
		return
	if skill == 2 and gap.length() > 5.0 and gap.length() < 15.0 and b.arrows > 0 and (goal.laden or goal.spec.get("bow", false)):
		h.way = gap.angle()
		b.captain.shoot()
	elif gap.length() < 2.8 and (skill == 2 or randf() < delta * 2.2): # an unsure thumb is slower
		b.captain.strike()


## To the end, as fast as the machine can.
static func through(b: Battle, skill: int, most := 240.0) -> float:
	var time := 0.0
	while not b.ended and time < most:
		lead(b, skill, 0.05)
		b.tick(0.05)
		time += 0.05
	return time
