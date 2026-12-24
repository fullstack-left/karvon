extends SceneTree
## The places on the map (tasks 2.7, 2.8): nothing stands in another thing, on
## a road or outside its wall, and a caravan can ride to every one of them.
##   godot --headless --path game -s tests/places.gd

var bad := 0
var map: Dictionary = Karvon.load_world().map
var ground := Ground.load_file()


func _initialize() -> void:
	var places := Places.new(ground, map)
	root.add_child(places)
	for id: String in map.places:
		_check(Plan.all().places.has(id), id + ": binolari yozilmagan (joylar.json)")
	for id: String in map.places:
		var ready: Node = (load(Places.FILE % id) as PackedScene).instantiate()
		_check(ready.get_meta("made_from") == load("res://tools/joylar.gd").fingerprint(),
				id + ": eskirgan, `godot --headless --path game -s tools/joylar.gd`")
		ready.free()
	for id: String in Plan.all().places:
		_check(map.places.has(id), id + ": xaritada yo'q")
		_plan(Plan.new(map, id))
		places.follow(map.places[id].pos, true)
	_roads(places)
	_neighbours()
	print("NATIJA: hammasi joyida" if bad == 0 else "XATO: %d ta" % bad)
	places.free()
	quit(mini(bad, 1))


func _check(ok: bool, what: String) -> void:
	if not ok:
		bad += 1
		if bad < 40:
			print("XATO: ", what)


func _plan(plan: Plan) -> void:
	var list := plan.pieces
	for i in list.size():
		var a: Dictionary = list[i]
		var wall: bool = "devori" in a.model or "burji" in a.model or "darvoza" in a.model
		if plan.spec.has("wall") and not wall and plan.inside(a.at, 0.0):
			_check(plan.inside(a.at, Plan.radius(a.model) * 0.72 + 1.0), "%s: %s devorga kirib qolgan" % [plan.id, a.model])
		_check(ground.height(a.at) > Ground.WATER + 0.2 or a.model == "kema", "%s: %s suvda turibdi" % [plan.id, a.model])
		_check(ground.slope(a.at).length() < 0.3, "%s: %s qiyalikda turibdi" % [plan.id, a.model])
		for j in i:
			var b: Dictionary = list[j]
			if wall and ("devori" in b.model or "burji" in b.model or "darvoza" in b.model):
				continue
			var need := (Plan.radius(a.model) + Plan.radius(b.model)) * 0.72
			_check(a.at.distance_to(b.at) > need, "%s: %s va %s ustma-ust (%d m, kerak %d)" % [plan.id, a.model, b.model, a.at.distance_to(b.at), need])


## A house of the suburb must not stand before the gate of the next place.
func _neighbours() -> void:
	var plans := {}
	for id: String in map.places:
		if Plan.all().places.has(id):
			plans[id] = Plan.new(map, id)
	for a: String in plans:
		for b: String in plans:
			if a >= b or map.places[a].pos.distance_to(map.places[b].pos) > 420.0:
				continue
			for p: Dictionary in plans[a].pieces:
				for q: Dictionary in plans[b].pieces:
					var need := (Plan.radius(p.model) + Plan.radius(q.model)) * 0.72
					_check(p.at.distance_to(q.at) > need, "%s dagi %s bilan %s dagi %s ustma-ust" % [a, p.model, b, q.model])


## Every road from end to end with nothing in the way, up to the gates.
func _roads(places: Places) -> void:
	for road: String in map.roads:
		var line: PackedVector2Array = map.roads[road].line
		var hit := {}
		for i in line.size() - 1:
			var far := line[i].distance_to(line[i + 1])
			for step in int(far / 3.0):
				var at := line[i].move_toward(line[i + 1], step * 3.0)
				if places.solid(at):
					var near: String = map.places.keys().reduce(func(a: String, b: String) -> String:
						return a if at.distance_to(map.places[a].pos) < at.distance_to(map.places[b].pos) else b)
					hit[near] = at
		for id: String in hit:
			_check(at_town(id, hit[id]), "%s: yo'lni %s dagi bino to'sib qo'ygan" % [road, id])


func at_town(id: String, at: Vector2) -> bool:
	return "sh" in map.places[id].type and at.distance_to(map.places[id].pos) < 50.0 # behind the gate the rules take over
