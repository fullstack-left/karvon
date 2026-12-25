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
	if f.target == null or not f.target.alive() or randf() < 0.01 or b.order == "yonimda" and f.target.far(b.hero) > 8.0:
		f.target = _duty(f)
	if f.target == null:
		f.going = _post(f)
		return
	var gap := f.target.place - f.place
	f.going = gap.normalized() if gap.length() > f.spec.reach - 0.45 else Vector2.ZERO
	if gap.length() < f.spec.reach and f.cool <= 0.0:
		f.swing_at(f.target.place, f.spec.wind, randi() % 2)


## Nobody to fight: he keeps his place, or walks beside the leader.
func _post(f: Fighter) -> Vector2:
	if b.order != "yonimda" or not b.hero.alive():
		return Vector2.ZERO
	var i := b.ours.find(f)
	var spot := b.hero.place + Vector2.from_angle(b.way + PI + (i - b.ours.size() / 2.0) * 0.55) * 2.6
	return (spot - f.place) * 0.6 if spot.distance_to(f.place) > 0.8 else Vector2.ZERO


## Thieves first, then whoever is near and has not enough men on him.
func _duty(f: Fighter) -> Fighter:
	var best: Fighter
	var least := INF
	for o in b.theirs:
		if not o.alive():
			continue
		var cost := f.far(o) + 3.5 * b.ours.filter(func(g: Fighter) -> bool: return g != f and g.target == o and g.alive()).size()
		cost -= 7.0 if o.laden else (5.0 if o.state == Fighter.LIFT else 0.0)
		if b.order == "saf" and not b.raid and o.place.distance_to(b.middle) > 11.0 and not o.laden:
			continue # does not leave the camels
		if b.order == "yonimda" and o.far(b.hero) > 8.0:
			continue
		if o.mount and o.rush == 1:
			cost += 6.0 # let him go, he comes back
		if cost < least:
			least = cost
			best = o
	return best


func bandit(f: Fighter) -> void:
	if f.mount:
		_rider(f)
		return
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
		lifted(f)
	elif f.state in [Fighter.REST, Fighter.STAGGER] and f.clock <= 0.0:
		f.begin(Fighter.FREE, 0.0)
	if f.state != Fighter.FREE:
		return
	if f.laden or f.fleeing:
		f.target = null
		f.going = (f.place - b.middle).normalized()
		away(f)
		return
	if (f.spec.get("thief", false) or b.mode == "qala" and not f.spec.get("bow", false) and f.target == null) and not b.raid and _steal(f):
		return
	_attack(f)


## The bale is off the camel and on his back; at a gate one more board is broken.
func lifted(f: Fighter) -> void:
	f.begin(Fighter.FREE, 0.0)
	if f.pack < 0 or b.packs[f.pack] != 0:
		f.pack = -1
		return
	if b.mode == "qala":
		b.packs[f.pack] = 2
		f.pack = -1
		b.shake = 0.8
		Sound.play("tovush/eshik_yopish", 1.0, 0.7)
		b.say("jangda.taxta")
		return
	b.packs[f.pack] = 1
	b.camels[f.pack].carry(false)
	f.shoulder()
	b.say("jangda.ogirladi")


## Far enough: whoever carries something has got away with it.
func away(f: Fighter) -> void:
	if f.place.distance_to(b.middle) <= Battle.EDGE:
		return
	if f.laden:
		b.packs[f.pack] = 2
		b.say("jangda.ketdi")
	if f.led:
		f.unload()
		f.pack = -1
		b.home(f)
		return
	f.state = Fighter.GONE
	f.node().visible = false


## Is there a bale within reach of this man? Then it is his (f.pack).
func near_bale(f: Fighter) -> bool:
	for i in b.packs.size():
		if b.packs[i] == 0 and f.place.distance_to(b.camel_at(i)) < 2.1 and not b.theirs.any(func(o: Fighter) -> bool: return o != f and o.pack == i and o.alive()):
			f.pack = i
			return true
	return false


## He rides through them, strikes once in passing, goes on and turns.
func _rider(f: Fighter) -> void:
	if f.state == Fighter.STAGGER and f.clock > 0.0:
		f.going = Vector2.from_angle(f.way) * 0.4
		return
	f.state = Fighter.FREE
	if f.fleeing:
		f.going = (f.place - b.middle).normalized()
		away(f)
		return
	if f.target == null or not f.target.alive():
		f.target = _prey(f)
		f.rush = 0
	if f.target == null:
		f.going = Vector2.ZERO
		return
	if f.rush == 0:
		f.going = (f.target.place - f.place).normalized()
		if f.far(f.target) < 2.0 + f.speed * 0.05:
			if f.cool <= 0.0:
				b.strike_man(f.target, f.hurt, f, true)
				f.body._clip = ""
				f.cool = 1.5
			f.rush = 1
			f.goal = f.place + Vector2.from_angle(f.way + randf_range(-0.3, 0.3)) * 13.0
	else:
		f.going = (f.goal - f.place).normalized()
		if f.place.distance_to(f.goal) < 2.5 or f.place.distance_to(b.middle) > Battle.EDGE - 2.0:
			f.rush = 0
			f.target = _prey(f)


func _prey(f: Fighter) -> Fighter:
	var best: Fighter
	var least := INF
	for o in b.ours:
		var cost := f.far(o) * (0.6 if o.led else 1.0) + randf() * 4.0
		if o.alive() and cost < least:
			least = cost
			best = o
	return best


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
		f.begin(Fighter.LIFT, b.book.steal * (1.35 if b.mode == "qala" else 1.0))
	return true


func _attack(f: Fighter) -> void:
	if f.target == null or not f.target.alive() or randf() < 0.004:
		f.target = null
		var least := INF
		for o in b.ours:
			if o.alive():
				var cost := f.far(o) * (0.9 if o.led else 1.0) + 2.0 * b.theirs.filter(func(t: Fighter) -> bool: return t != f and t.alive() and t.target == o).size()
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
	var turn: bool = not f.target.led or b.theirs.filter(func(t: Fighter) -> bool: return t != f and t.target == f.target and t.state == Fighter.WIND).size() < Battle.TOKENS
	if f.spec.get("spear", false) and gap.length() < 1.5: # too near for a long shaft
		f.going = -gap.normalized()
		return
	var hold: float = f.spec.reach - 0.4 if turn and f.cool < 0.5 else 3.1
	if gap.length() > hold:
		f.going = gap.normalized()
	elif gap.length() < hold - 0.8:
		f.going = -gap.normalized() * 0.5
	else:
		f.going = gap.orthogonal().normalized() * f.side * 0.35
	if turn and f.cool <= 0.0 and gap.length() < f.spec.reach:
		f.swing_at(f.target.place, f.spec.wind, 2 if f.spec.get("heavy", false) or f.spec.get("spear", false) else randi() % 2)
