class_name ArrivalScreen
extends Screen
## The first look at a town: the eye comes over the gate, past what the town is
## known for, and settles on the square. A touch ends it at once; whoever has
## been here often sees only the last part.

signal over

const LONG := 6.2 # seconds, the first two times
const SHORT := 2.6

var _plan: Plan
var _time := 0.0
var _whole := LONG
var _at: Array[Vector3] = [] # where the eye goes
var _to: Array[Vector3] = [] # and what it looks at
var _angle := 56.0
var _name: Label
var _under: Label


func _init(owner_game: Game, town: String, often: bool) -> void:
	super(owner_game)
	in_the_open = true
	_whole = SHORT if often else LONG
	_plan = Plan.new(game.world.places.map, town, false)
	var ground := game.world.ground
	var view: Array = _plan.spec.view
	var last := ground.spot(_plan.spot(view[0], view[1])) + Vector3.UP * float(view[2])
	var square := ground.spot(_plan.spot(view[3], view[4])) + Vector3.UP * float(view[5])
	_angle = view[6]
	var mark: Array = _plan.spec.belgi # what the town is known for: where, how high, how wide
	var wide := float(mark[3])
	var known := ground.spot(_plan.spot(mark[0], mark[1])) + Vector3.UP * float(mark[2])
	# Out beyond the square, so that the mark is passed on the way in
	var flat := Vector3(known.x - last.x, 0, known.z - last.z)
	var out := flat.normalized() if flat.length() > 1.0 else Vector3.RIGHT
	var side := out.cross(Vector3.UP)
	_at = [known + out * (50.0 + wide) + side * (22.0 + wide) + Vector3.UP * (22.0 - float(mark[2]) * 0.4), known + out * 6.0 + side * (20.0 + wide) + Vector3.UP * (13.0 + wide * 0.15), last + (last - square).normalized() * 6.0 + Vector3.UP * 9.0, last]
	_to = [known - Vector3.UP * float(mark[2]) * 0.4, known - Vector3.UP * float(mark[2]) * 0.3, square, square]
	for i in 3: # never under a hill
		_at[i].y = maxf(_at[i].y, ground.height(Ground.flat(_at[i])) + 7.0)


func _build() -> void:
	_name = Kit.small(Kit.label(game.place_name(_plan.id), "Sarlavha", HORIZONTAL_ALIGNMENT_CENTER), 76) as Label
	_under = Kit.small(Kit.label(Loc.t("kirish." + _plan.id), "Nom", HORIZONTAL_ALIGNMENT_CENTER), 30) as Label
	for l: Label in [_name, _under]:
		l.add_theme_constant_override("outline_size", 16)
		l.add_theme_color_override("font_outline_color", Kit.DARK)
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var words := Kit.column([_name, _under], -6, BoxContainer.ALIGNMENT_END)
	add_child(words)
	words.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	words.offset_bottom = -58
	words.mouse_filter = Control.MOUSE_FILTER_IGNORE


func _gui_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch and event.pressed or event is InputEventMouseButton and event.pressed:
		back()


func back() -> void:
	over.emit()


func _process(delta: float) -> void:
	_time += minf(delta, 0.05 * Engine.time_scale)
	if _time >= _whole:
		over.emit()
		return
	var t := _time / _whole
	if _whole < LONG:
		t = lerpf(0.62, 1.0, t)
	look(smoothstep(0.0, 1.0, t))
	var shown := smoothstep(0.0, 0.5, _time) * smoothstep(0.0, 0.6, _whole - _time)
	_name.modulate.a = shown
	_under.modulate.a = shown


## `t` from 0 to 1 along the way.
func look(t: float) -> void:
	var from := _along(_at, t)
	var way := _along(_to, t) - from
	game.world.look(from, Vector2(atan2(way.y, Vector2(way.x, way.z).length()), atan2(-way.x, -way.z)), lerpf(62.0, _angle, t))


## A smooth line through the points (Catmull-Rom).
static func _along(points: Array[Vector3], t: float) -> Vector3:
	var n := points.size() - 1
	var i := mini(int(t * n), n - 1)
	var part := t * n - i
	return points[i].cubic_interpolate(points[i + 1], points[maxi(i - 1, 0)], points[mini(i + 2, n)], part)
