class_name BellPlay
extends Play
## Under the sand of the valley ring the bells of forty camels. One rides after
## the sound; for those who play without it the sand beats on the side the
## sound comes from. Three heaps of bells: thirteen, twenty-six, thirty-nine.

const HEAPS := [13, 26, 39]
const DIG := 5.5 # metres
const HEAR := 95.0
const FAST := 6.4

var _spots: Array[Vector2] = []
var _now := 0
var _bell := AudioStreamPlayer3D.new()
var _ring := 0.0
var _time := 0.0
var _heaps: Array[Node3D] = []
var _count: Label
var _face := Control.new()


func begin() -> void:
	var world := game.world
	world.stage.clear()
	world.unlook()
	world.caravan.visible = false
	world.rider.top = FAST
	game.riding_play = true
	var at := world.rider.place
	var way := world.rider.heading
	for i in HEAPS.size():
		at = _next_spot(at, way)
		way = (at - world.rider.place).angle()
		_spots.append(at)
	_bell.stream = load("res://assets/ovoz/tovush/qongiroq_orta_1.ogg")
	_bell.bus = "Sado"
	_bell.unit_size = 14.0
	_bell.max_distance = 140.0
	world.add_child(_bell)
	_move_bell()
	task(Loc.t("oyin.qongiroq"))


func _next_spot(from: Vector2, way: float) -> Vector2:
	for i in 60:
		var p := from + Vector2.from_angle(way + randf_range(-1.5, 1.5)) * randf_range(38.0, 62.0)
		if game.world.rider._closed(p) == "" and game.world.ground.height(p) > Ground.WATER + 0.5:
			return p
	return from + Vector2.from_angle(way) * 30.0


func leave() -> void:
	game.world.caravan.visible = true
	_bell.queue_free()
	for h in _heaps:
		h.queue_free()


func dress() -> void:
	_face.set_anchors_preset(Control.PRESET_FULL_RECT)
	_face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_face.draw.connect(_draw_sound)
	add_child(_face)
	_count = Kit.small(Kit.label("0 / 40", "RaqamKatta", HORIZONTAL_ALIGNMENT_CENTER), 54) as Label
	_count.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_count)
	_count.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_count.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_count.position.y = 96


func _move_bell() -> void:
	_bell.position = game.world.ground.spot(_spots[_now]) + Vector3.UP


func tick(delta: float) -> void:
	_time += delta
	_ring -= delta
	_face.queue_redraw()
	var far := game.world.rider.place.distance_to(_spots[_now])
	if _ring <= 0.0: # the nearer, the more often
		_ring = lerpf(0.75, 2.1, clampf(far / HEAR, 0.0, 1.0))
		_bell.pitch_scale = randf_range(0.94, 1.05)
		_bell.play()
		_time = 0.0
	if far < DIG:
		_dig()


func _dig() -> void:
	var heap := Scenery._model("koza")
	heap.position = game.world.ground.spot(_spots[_now]) + Vector3.UP * -0.1
	game.world.add_child(heap)
	_heaps.append(heap)
	_count.text = "%d / 40" % HEAPS[_now]
	Sound.play("tovush/qongiroq_katta_2", 0.9)
	says(Loc.t("oyin.qongiroq_%d" % (_now + 1)), Kit.YELLOW)
	_now += 1
	if _now >= HEAPS.size():
		_now = HEAPS.size() - 1
		end(GOOD)
	else:
		_move_bell()


## Waves at the side of the screen the sound comes from.
func _draw_sound() -> void:
	if _now >= _spots.size() or _spots.is_empty():
		return
	var world := game.world
	var to := _spots[_now] - world.rider.place
	var off := angle_difference(world.rig.yaw, to.angle()) # left is more
	var near := 1.0 - clampf(to.length() / HEAR, 0.0, 0.85)
	var c := size / 2.0 + Vector2(-sin(off) * size.x * 0.40, -cos(off) * size.y * 0.30 + 20.0)
	for i in 3:
		var run := clampf(_time * 1.5 - i * 0.22, 0.0, 1.0)
		if run > 0.0 and run < 1.0:
			_face.draw_arc(c, 16.0 + 62.0 * run * (0.6 + near), 0.0, TAU, 40, Color(1.0, 0.86, 0.45, (1.0 - run) * (0.35 + 0.65 * near)), 5.0, true)
	_face.draw_circle(c, 7.0, Color(1.0, 0.86, 0.45, 0.4 + 0.6 * near))
