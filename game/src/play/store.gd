class_name StorePlay
extends Play
## Shokir's storehouse by night. The watchman walks up and down with his torch;
## one runs from heap to heap behind his back. Four runs to the chest. Whoever
## leaves by the button trusts to luck, as the quest says.

const SKY := 170.0
const HEAPS := [-7.2, -3.6, 0.0, 3.6] # where one can hide, metres along the wall
const CHEST := 7.0
const RUN := 3.4 # metres per second
const WALK := 1.55
const EDGE := 6.6 # the watchman turns here
const SIGHT := 4.4 # so far he sees ahead
const HEEL := 1.5 # and what he hears behind him
const LUCK := "tavakkal"

var _root := Node3D.new()
var _man: Person
var _guard: Person
var _lamp := OmniLight3D.new()
var _x := HEAPS[0] as float
var _to := 0 # the heap one is at or runs to; the last one is the chest
var _runs := false
var _gx := 4.0
var _way := -1.0
var _stop := 0.0
var _next_stop := 3.0
var _caught := -1.0
var _button: Button


func _init(owner_game: Game) -> void:
	super(owner_game)
	skipped = LUCK


func begin() -> void:
	var world := game.world
	world.stage.clear()
	world.show_hour(100.0)
	world.add_child(_root)
	_root.position = world.ground.spot(world.rider.place) + Vector3.UP * SKY
	_root.add_child(WallPlay.bricks(20.0, 4.6))
	for i in HEAPS.size():
		_put(["qoplar", "gilamlar", "qoplar", "qoplar"][i], Vector3(HEAPS[i], 0.0, 1.75), 0.0 if i != 1 else PI / 2.0, 1.0)
		_put(["qoplar", "qoplar", "gilamlar", "qoplar"][i], Vector3(HEAPS[i] + 0.1, 0.32, 1.65), 1.9, 0.72)
	_put("sandiq", Vector3(CHEST, 0.0, 0.75), PI, 1.0)
	_put("koza", Vector3(5.6, 0.05, 0.7), 0.4, 0.7)
	_man = _person("karvonboshi", 0.72)
	_guard = _person("qoriqchi_2", 3.1)
	_guard.play("yurish", 0.0)
	var torch := Scenery._model("mashala")
	torch.position = Vector3(-0.30, 1.22, -0.24)
	torch.rotation.x = -0.12
	_guard.add_child(torch)
	var flame := Fire.new()
	flame.scale = Vector3.ONE * 0.22
	flame.position.y = 0.52
	flame.get_child(0).visible = false
	flame.light.visible = false
	flame.set_process(false)
	torch.add_child(flame)
	_lamp.light_color = Color("#ffb066")
	_lamp.omni_range = 5.2
	_lamp.light_energy = 2.6
	_root.add_child(_lamp)
	task(Loc.t("oyin.ombor"))
	_place(0.0)
	world.look(_root.position + Vector3(0.0, 3.1, 11.8), Vector2(-0.13, 0.0), 40.0)


func leave() -> void:
	_root.queue_free()


func dress() -> void:
	_button = Kit.button(Loc.t("oyin.ombor_yugur"), "TugmaSariq", run_on, "", 96)
	add_child(_button)
	_button.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_button.custom_minimum_size.x = 420
	_button.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_button.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_button.position.y -= 18


func _put(name: String, at: Vector3, turn: float, big: float) -> void:
	var m := Scenery._model(name)
	m.position = at
	m.rotation.y = turn
	m.scale = Vector3.ONE * big
	_root.add_child(m)


func _person(model: String, z: float) -> Person:
	var p := Person.new(model)
	p.position.z = z
	_root.add_child(p)
	return p


## Up and to the next heap; there is no way back.
func run_on() -> void:
	if _runs or _caught >= 0.0 or _to >= HEAPS.size():
		return
	_to += 1
	_runs = true
	Sound.play("tovush/qadam_qum_2", 0.5)


## Would he be seen now, standing in the open at `x`?
func sees(x: float) -> bool:
	var ahead := (x - _gx) * _way
	return ahead > -HEEL and ahead < SIGHT


func tick(delta: float) -> void:
	if _caught >= 0.0:
		_caught += delta
		_place(delta)
		if _caught > 1.7:
			end(BAD)
		return
	_watchman(delta)
	if _runs:
		var goal: float = CHEST - 0.9 if _to >= HEAPS.size() else HEAPS[_to]
		_x = move_toward(_x, goal, RUN * delta)
		var from: float = HEAPS[_to - 1]
		if absf(_x - from) > 0.7 and absf(_x - goal) > 0.7 and sees(_x):
			_caught = 0.0
			_runs = false
			_way = signf(_x - _gx)
			_guard.play("himoya", 0.15)
			_man.play("zarba", 0.1)
			Sound.play("tovush/qilich_sugurish", 0.9)
			says(Loc.t("oyin.ombor_tutildi"), Color("#FF9A8A"))
		elif _x == goal:
			_runs = false
			if _to >= HEAPS.size():
				Sound.play("tovush/eshik_ochish", 0.8)
				says(Loc.t("oyin.ombor_topildi"), Kit.YELLOW)
				end(GOOD)
				return
	_place(delta)


## Up and down; now and then he stops, listens, and may turn on his heel.
func _watchman(delta: float) -> void:
	if _stop > 0.0:
		_stop -= delta
		if _stop <= 0.0:
			if absf(_gx) > EDGE - 0.1 or randf() < 0.35:
				_way = -_way
			_next_stop = randf_range(2.4, 5.0)
		return
	_gx += _way * WALK * delta
	_next_stop -= delta
	if absf(_gx) >= EDGE:
		_gx = clampf(_gx, -EDGE, EDGE)
		_stop = 0.9
	elif _next_stop <= 0.0:
		_stop = 1.0


func _place(delta: float) -> void:
	_man.position.x = _x
	_man.rotation.y = lerp_angle(_man.rotation.y, -PI / 2.0 if _runs else 0.0, 1.0 - exp(-12.0 * delta)) # the models look towards -z
	if _caught < 0.0:
		_man.play("yugurish" if _runs else "holsiz", 0.18)
		_guard.play("yurish" if _stop <= 0.0 else "tinglash", 0.25)
	_guard.position.x = _gx
	_guard.rotation.y = lerp_angle(_guard.rotation.y, -PI / 2.0 * _way, 1.0 - exp(-7.0 * delta))
	_lamp.position = Vector3(_gx + 0.9 * _way, 1.9, 2.7)
	_button.disabled = _runs
	for p: Person in [_man, _guard]:
		p.step(delta, 6.0)
