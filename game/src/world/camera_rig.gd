class_name CameraRig
extends Node3D
## The view from behind the rider (after camera_rig.gd of the owner's avtodrom).
## Alone it swings behind the rider, so one thumb on the stick is enough;
## dragging turns it, pinching or the wheel brings it closer.

const FAR := 10.5 # metres from the pivot
const ASIDE := 2.6 # to the right, past the camels that follow
const PIVOT := 2.5 # metres above the ground: the rider's shoulders
const PITCH := 0.27 # radians above the horizon
const LOW := -0.55 # looking up at the stars
const HIGH := 1.1
const CLEAR := 0.7 # metres kept above the sand
const WAIT := 1.4 # seconds after the finger is lifted
const BACK := 1.3 # how fast it swings back, per second
const DRAG := 1.1 # a drag over the whole screen turns this many full circles

static var _from := Transform3D() # the eye of this frame, for `sees`
static var _wide := 0.0 # half of the picture at one metre, 0: there is no camera

var rider: Rider
var camera := Camera3D.new()
var yaw := 0.0 # map direction the camera looks to
var pitch := PITCH
var rest := PITCH # the pitch it returns to by itself
var zoom := 1.0
var beside := ASIDE
var dragging := false
var _idle := 9.0
var _pivot := Vector3.ZERO


func _init(who: Rider) -> void:
	rider = who
	camera.far = Heaven.far() + 20.0
	camera.near = 0.2
	camera.fov = 60.0
	add_child(camera)


## Call when the camera stands where this frame is seen from.
func note() -> void:
	_from = camera.transform
	var screen := camera.get_viewport().get_visible_rect().size if camera.is_inside_tree() else Vector2.ZERO
	_wide = tan(deg_to_rad(camera.fov) / 2.0) * screen.x / screen.y if screen.y > 0.0 else 0.0


## Can a body of `size` metres at this place be in the picture? What is above
## and below counts as seen.
static func sees(at: Vector3, size := 2.6) -> bool:
	if _wide <= 0.0:
		return true
	var off := at - _from.origin
	var deep := -_from.basis.z.dot(off)
	return deep > -size and absf(_from.basis.x.dot(off)) < maxf(deep, 0.0) * _wide + size * (1.0 + _wide)


func _exit_tree() -> void:
	_wide = 0.0


func reset() -> void:
	yaw = rider.heading
	pitch = rest
	_pivot = rider.position + Vector3.UP * PIVOT
	_look()


func drag(pixels: Vector2, screen_width: float) -> void:
	_idle = 0.0
	var turn := TAU * DRAG / maxf(screen_width, 1.0)
	yaw = wrapf(yaw - pixels.x * turn, -PI, PI)
	pitch = clampf(pitch + pixels.y * turn * 0.6, LOW, HIGH)


func zoom_by(factor: float) -> void:
	zoom = clampf(zoom * factor, 0.6, 2.2)


func step(delta: float) -> void:
	_idle = 0.0 if dragging else _idle + delta
	if _idle > WAIT and rider.speed > 0.5:
		# Riding towards the camera must not make it spin: the further the
		# rider looks away, the gentler it follows.
		var off := angle_difference(yaw, rider.heading)
		var pull := 1.0 - 0.85 * smoothstep(1.6, 3.0, absf(off))
		yaw = wrapf(yaw + off * (1.0 - exp(-BACK * pull * delta)), -PI, PI)
		pitch = lerpf(pitch, rest, 1.0 - exp(-BACK * 0.6 * delta))
	var goal := rider.position + Vector3.UP * PIVOT
	# Up and down softly, so the steps of the sand do not shake the picture
	_pivot = Vector3(goal.x, lerpf(_pivot.y, goal.y, 1.0 - exp(-7.0 * delta)), goal.z)
	_look()


func _look() -> void:
	var back := Vector3(-cos(yaw) * cos(pitch), sin(pitch), sin(yaw) * cos(pitch))
	var far := FAR * zoom
	# Aside only while looking along the caravan from behind
	var aside := beside * maxf(0.0, cos(angle_difference(yaw, rider.heading))) * zoom
	var right := Vector3(sin(yaw), 0, cos(yaw)) * aside
	var spot := _pivot + right + back * far
	# Sand between the camera and the rider: come closer instead of diving in
	for i in range(1, 7):
		var p := _pivot + (right + back * far) * i / 6.0
		var floor_here := maxf(rider.ground.height(Ground.flat(p)), Ground.WATER) + CLEAR
		if p.y < floor_here:
			spot = p if i > 2 else _pivot + (right + back * far) * 0.4
			spot.y = maxf(rider.ground.height(Ground.flat(spot)), Ground.WATER) + CLEAR
			break
	camera.position = spot
	# When the sand has lifted the camera, the wanted pitch still turns the view up
	var aim := _pivot + right * 0.45
	if pitch < 0.0:
		aim = spot - back * far
	camera.look_at_from_position(spot, aim)
