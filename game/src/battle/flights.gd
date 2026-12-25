class_name Flights
extends RefCounted
## What moves through a battle without a will: arrows, those from the wall of
## one's own fort too, and horses that have lost their riders.

var b: Battle
var _aim_in := 2.0
var _loose: Array = [] # [horse, place, way, seconds]
var _shots: Array = [] # [from, to, seconds left, seconds in all, hurt, aimed at an enemy?, node, place]


func _init(battle: Battle) -> void:
	b = battle


func step(delta: float) -> void:
	_fly(delta)
	_watch(delta)
	_run_off(delta)


func let_go(horse: Camel, at: Vector2, way: float) -> void:
	_loose.append([horse, at, way, 3.5])


func loose(a: Vector3, at: Vector2, seconds: float, hurt: float, ours_shot: bool) -> void:
	var m := Scenery._model("oq_q")
	b.add_child(m)
	var end := b.world.ground.spot(at) + Vector3.UP * 1.15
	m.position = a
	m.look_at_from_position(a, end, Vector3.UP if absf((end - a).normalized().y) < 0.98 else Vector3.RIGHT)
	m.rotate_object_local(Vector3.RIGHT, -PI / 2.0)
	_shots.append([a, end, seconds, seconds, hurt, ours_shot, m, at])
	Sound.play("tovush/qanot", 0.8, 1.6)


func _fly(delta: float) -> void:
	for s: Array in _shots.duplicate():
		s[2] -= delta
		s[6].position = (s[0] as Vector3).lerp(s[1], 1.0 - maxf(0.0, s[2]) / s[3])
		if s[2] > 0.0:
			continue
		_shots.erase(s)
		s[6].queue_free()
		for o: Fighter in (b.theirs if s[5] else b.ours):
			if o.alive() and o.state != Fighter.DODGE and o.place.distance_to(s[7]) < (1.05 if o.mount == null else 1.7):
				var from := Vector2(s[0].x, -s[0].z)
				if (o.state == Fighter.GUARD or o.spec.get("shield", false) and o.state == Fighter.FREE) and o.faces(from, 1.3):
					Sound.play("tovush/qilich_zarba_2", 0.7, 1.4)
					b.shake = 0.3
				else:
					b.wound(o, s[4], from, false)
				break


## Archers on the wall of one's own fort.
func _watch(delta: float) -> void:
	_aim_in -= delta
	if b.towers < 1 or _aim_in > 0.0 or b.broken or b._after > 0.0:
		return
	_aim_in = float(b.book.tower[0]) / b.towers
	var near: Fighter
	for f in b.theirs:
		if f.alive() and (near == null or f.place.distance_to(b.middle) < near.place.distance_to(b.middle)):
			near = f
	if near == null or near.place.distance_to(b.middle) > 18.0:
		return
	var side: Vector2 = Vector2.from_angle(b.way + PI / 2.0) * [-7.0, 7.0].pick_random()
	loose(b.world.ground.spot(b.middle - Vector2.from_angle(b.way) * 4.0 + side) + Vector3.UP * 5.2, near.place + near.going * near.speed * 0.3, 0.4, float(b.book.tower[1]) * (1.0 + b.book.title_hurt * b.k.title), true)


func _run_off(delta: float) -> void:
	for l: Array in _loose.duplicate():
		l[3] -= delta
		l[1] += Vector2.from_angle(l[2]) * 9.0 * delta
		var horse: Camel = l[0]
		if horse.get_parent() == null:
			b.add_child(horse)
		horse.position = b.world.ground.spot(l[1])
		horse.rotation.y = lerp_angle(horse.rotation.y, l[2] - PI / 2.0, 1.0 - exp(-5.0 * delta))
		horse.step(delta, 9.0, b.world.rig.camera.position.distance_to(horse.position))
		if l[3] <= 0.0:
			_loose.erase(l)
			horse.queue_free()
