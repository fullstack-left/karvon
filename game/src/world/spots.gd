class_name Spots
extends Node3D
## What the errands of the board have put into the open land: a den, the last
## camp of a lost caravan, three stones over a treasure. Only the nearest one
## stands there, and only when one can see it (data/sahna.json: "uya" ...).

const NEAR := 260.0 # metres from the leader
const LOOKS := {"ov": ["uya", "uya_odam"], "qaytar": ["uya", "uya_odam"], "qidiruv": ["iz_joyi"], "xazina": ["uch_tosh"], "talon": ["dam"]}

var world: World
var known: Array = [] # [[job, number, pos]], see Board.spots
var parts: Array[Scenery] = [] # the camp and its people
var _shown := ""
var _looked := Vector2.INF


func _init(land: World) -> void:
	world = land


func know(k: Karvon) -> void:
	known = Board.spots(k)
	_looked = Vector2.INF


func drop() -> void:
	for p in parts:
		p.queue_free()
	parts.clear()
	_shown = ""


## The men get up from the fire: from here on the battle shows them.
func rouse() -> void:
	while parts.size() > 1:
		parts.pop_back().queue_free()


func step(delta: float, eye: Vector3) -> void:
	var here := world.rider.place
	if world.riding and here.distance_squared_to(_looked) > 16.0:
		_looked = here
		_follow(here)
	for p in parts:
		p.step(delta, eye)


func _follow(here: Vector2) -> void:
	var best: Array = []
	var least := NEAR
	for s: Array in known:
		if s[2].distance_to(here) < least:
			least = s[2].distance_to(here)
			best = s
	var name := "" if best.is_empty() else "%d_%d" % [best[0].id, best[1]]
	if name == _shown:
		return
	drop()
	_shown = name
	if best.is_empty():
		return
	world.terrain.scatter.flora.keep_clear(best[2], 14.0)
	for look: String in LOOKS[best[0].kind]:
		var p := Scenery.new(world, best[2], (best[2] - here).angle())
		add_child(p)
		p.fill(Scenery.book()[look])
		parts.append(p)
