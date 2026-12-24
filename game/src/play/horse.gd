class_name HorsePlay
extends Play
## The last horse of Hazorasp. It feeds and lets one come nearer; when it looks
## up, whoever moves has frightened it. Held button: a step closer.

const FAR := 15.0 # metres
const NEAR := 2.1
const STEP := 1.55 # metres per second
const NIGHTS := 3
const FEEL := 0.5 # seconds one may still be moving when it looks up

var _far := FAR
var _looks := false
var _left := 2.2
var _look := 0.0 # seconds since it looked up
var _night := 0
var _flight := -1.0
var _horse: Camel
var _way := 0.0
var _hold: Button


func begin() -> void:
	_come()


func _come() -> void:
	game.world.stage.dress("oq_ot")
	_horse = game.world.stage.scenery.animals[0]
	_way = _horse.rotation.y
	_far = FAR
	_flight = -1.0
	_calm()
	_eye()
	task(Loc.t("oyin.ot"))


func dress() -> void:
	_hold = Kit.button(Loc.t("oyin.ot_yur"), "TugmaSariq", Callable(), "", 96)
	add_child(_hold)
	_hold.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_hold.custom_minimum_size.x = 420
	_hold.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_hold.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_hold.position.y -= 18


func tick(delta: float) -> void:
	if _flight >= 0.0:
		_run_away(delta)
		return
	var steps := walks()
	_look = _look + delta if _looks else 0.0
	_left -= delta
	if _left <= 0.0:
		if _looks:
			_calm()
		else:
			_looks = true
			_left = randf_range(1.0, 1.9)
			Sound.play("tovush/qadam_qum_3", 0.6)
	# It turns its head to who comes, and back to the grass
	_horse.rotation.y = lerp_angle(_horse.rotation.y, _way + (deg_to_rad(-78.0) if _looks else 0.0), 1.0 - exp(-7.0 * delta))
	if steps and _look > FEEL:
		_flight = 0.0
		_night += 1
		says(Loc.t("oyin.ot_qochdi"), Color("#FF9A8A"))
		return
	if steps:
		_far -= STEP * delta
		_eye()
	if _far <= NEAR:
		says(Loc.t("oyin.ot_keldi"), Color("#9BE8A6"))
		Sound.play("tovush/tuya_ovoz_1", 0.4, 1.7)
		end(GOOD)


## Is the player going nearer now?
func walks() -> bool:
	return _hold.button_pressed


func _calm() -> void:
	_looks = false
	_left = randf_range(1.5, 3.2)


func _run_away(delta: float) -> void:
	_flight += delta
	_horse.rotation.y = lerp_angle(_horse.rotation.y, _way + PI * 0.55, 1.0 - exp(-6.0 * delta))
	var to := Vector2.from_angle(_horse.rotation.y + PI / 2.0) * minf(_flight * 9.0, 10.0) * delta
	_horse.position = game.world.ground.spot(Vector2(_horse.position.x, -_horse.position.z) + to)
	_horse.step(delta, minf(_flight * 9.0, 10.0), 20.0)
	if _flight > 2.4:
		if _night >= NIGHTS:
			end(BAD)
		else:
			_come()
			says(Loc.t("oyin.ot_kecha", {"n": _night + 1}))


## Eyes of a man who walks bent.
func _eye() -> void:
	var stage := game.world.stage
	var at := Vector2(_horse.position.x, -_horse.position.z)
	var from := at + Vector2.from_angle(game.world.rider.heading + PI + 0.12) * _far
	stage._aim(from, 1.35 + 0.03 * sin(_far * 5.0), _horse.position + Vector3.UP * 1.25, 40.0, 0.05)
