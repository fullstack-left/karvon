class_name Minds
extends RefCounted
## What the guards and the bandits in a battle want, thought anew in every
## frame. A guard drives thieves from the camels and does not run far from
## them; a bandit is a thief, an archer or a swordsman, see data/jang.json.

var b: Battle


func _init(battle: Battle) -> void:
	b = battle


func guard(f: Fighter) -> void:
	if f.state == Fighter.WIND and f.clock <= 0.0:
		b.blow(f, f.spec.reach, 1.0, f.hurt, false)
		f.begin(Fighter.REST, 0.35)
		f.cool = f.spec.rest * randf_range(0.8, 1.3)
	elif f.state in [Fighter.REST, Fighter.STAGGER] and f.clock <= 0.0:
		f.begin(Fighter.FREE, 0.0)
	if f.state != Fighter.FREE:
		return
	if f.target == null or not f.target.alive() or randf() < 0.01:
		f.target = _duty(f)
	if f.target == null:
		f.going = Vector2.ZERO
		return
	var gap := f.target.place - f.place
	f.going = gap.normalized() if gap.length() > f.spec.reach - 0.45 else Vector2.ZERO
	if gap.length() < f.spec.reach and f.cool <= 0.0:
		f.swing_at(f.target.place, f.spec.wind, randi() % 2)


## Thieves first, then whoever is near and has not enough men on him.
func _duty(f: Fighter) -> Fighter:
	var best: Fighter
	var least := INF
	for o in b.theirs:
		if not o.alive():
			continue
		var cost := f.far(o) + 3.5 * b.ours.filter(func(g: Fighter) -> bool: return g != f and g.target == o and g.alive()).size()
		cost -= 7.0 if o.laden else (5.0 if o.state == Fighter.LIFT else 0.0)
		if not b.raid and o.place.distance_to(b.middle) > 11.0 and not o.laden:
			continue # does not leave the b.camels
		if cost < least:
			least = cost
			best = o
	return best


func bandit(f: Fighter) -> void:
	if f.state == Fighter.WIND and f.clock <= 0.0:
		b.blow(f, f.spec.reach, 0.8, f.hurt, f.spec.get("heavy", false))
		if f.state == Fighter.WIND: # not thrown back by a shield
			f.begin(Fighter.REST, 0.45)
		f.cool = f.spec.rest * randf_range(0.8, 1.4)
	elif f.state == Fighter.DRAW and f.clock <= 0.0:
		if f.target:
			b.loose(f, f.target.place + f.target.going * f.target.speed * 0.25, 0.42, f.hurt, false)
		f.begin(Fighter.REST, 0.5)
		f.cool = f.spec.rest * randf_range(0.9, 1.5)
	elif f.state == Fighter.LIFT and f.clock <= 0.0:
		f.begin(Fighter.FREE, 0.0)
		b.packs[f.pack] = 1
		b.camels[f.pack].carry(false)
		f.shoulder()
		b.say("jangda.ogirladi")
	elif f.state in [Fighter.REST, Fighter.STAGGER] and f.clock <= 0.0:
		f.begin(Fighter.FREE, 0.0)
	if f.state != Fighter.FREE:
		return
	if f.laden or f.fleeing:
		f.target = null
		f.going = (f.place - b.middle).normalized()
		if f.place.distance_to(b.middle) > Battle.EDGE:
			if f.laden:
				b.packs[f.pack] = 2
				b.say("jangda.ketdi")
			f.state = Fighter.GONE
			f.body.visible = false
		return
	if f.spec.get("thief", false) and not b.raid and _steal(f):
		return
	_attack(f)


## To the nearest camel that still has its bale and no other thief.
func _steal(f: Fighter) -> bool:
	if f.pack < 0 or b.packs[f.pack] != 0:
		f.pack = -1
		var least := INF
		for i in b.packs.size():
			var far := f.place.distance_to(b.camel_at(i))
			if b.packs[i] == 0 and far < least and not b.theirs.any(func(o: Fighter) -> bool: return o != f and o.pack == i and o.alive()):
				least = far
				f.pack = i
	if f.pack < 0:
		return false
	f.target = null
	var gap := b.camel_at(f.pack) - f.place
	f.going = gap.normalized()
	if gap.length() < 1.75:
		f.look(b.camel_at(f.pack))
		f.begin(Fighter.LIFT, b.book.steal)
	return true


func _attack(f: Fighter) -> void:
	if f.target == null or not f.target.alive() or randf() < 0.004:
		f.target = null
		var least := INF
		for o in b.ours:
			if o.alive():
				var cost := f.far(o) * (0.9 if o == b.hero else 1.0) + 2.0 * b.theirs.filter(func(t: Fighter) -> bool: return t != f and t.alive() and t.target == o).size()
				if cost < least:
					least = cost
					f.target = o
	if f.target == null:
		f.going = Vector2.ZERO
		return
	var gap := f.target.place - f.place
	if f.spec.get("bow", false):
		f.going = -gap.normalized() if gap.length() < 6.0 else (gap.normalized() if gap.length() > 12.5 else gap.orthogonal().normalized() * f.side * 0.3)
		if f.cool <= 0.0 and gap.length() < f.spec.reach:
			f.draw_bow(f.target.place, f.spec.wind)
		return
	var turn: bool = f.target != b.hero or b.theirs.filter(func(t: Fighter) -> bool: return t != f and t.target == b.hero and t.state == Fighter.WIND).size() < Battle.TOKENS
	var hold: float = f.spec.reach - 0.4 if turn and f.cool < 0.5 else 3.1
	if gap.length() > hold:
		f.going = gap.normalized()
	elif gap.length() < hold - 0.8:
		f.going = -gap.normalized() * 0.5
	else:
		f.going = gap.orthogonal().normalized() * f.side * 0.35
	if turn and f.cool <= 0.0 and gap.length() < f.spec.reach:
		f.swing_at(f.target.place, f.spec.wind, 2 if f.spec.get("heavy", false) else randi() % 2)
