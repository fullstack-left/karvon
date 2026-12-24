class_name Touch
extends Control
## Fingers to orders. A thumb on the lower left gets a stick under it; it can
## be locked by pushing it up past the ring, and the rider goes on by itself.
## Any other finger turns the camera, two of them zoom. The keyboard and the
## mouse do the same on a computer.

const RADIUS := 84.0 # of the stick, in design pixels (1280 x 720)
const LOCK := 1.75 # how far up, in radii, the lock is
const SIDE := 0.45 # the share of the screen that belongs to the stick

var rider: Rider
var rig: CameraRig
var stick := -1 # finger index
var origin := Vector2.ZERO
var knob := Vector2.ZERO # -1..1
var locked := false
var fingers := {} # camera fingers: index -> position
var _near_lock := false
var asleep := false: # nobody rides now: the ring is not shown
	set(value):
		if asleep != value:
			asleep = value
			queue_redraw()
var pilot := Callable() # steers while nobody touches the stick, see Guide


func _init(who: Rider, view: CameraRig) -> void:
	rider = who
	rig = view
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		if event.pressed:
			_down(event.index, event.position)
		else:
			_up(event.index)
	elif event is InputEventScreenDrag:
		_move(event.index, event.position, event.relative)
	elif event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_RIGHT:
		rig.drag(event.relative * Options.turn, size.x)
	elif event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			rig.zoom_by(0.92)
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			rig.zoom_by(1.09)


func _down(finger: int, at: Vector2) -> void:
	var from_side := size.x - at.x if Options.right_stick else at.x
	if stick < 0 and from_side < size.x * SIDE and at.y > size.y * 0.25:
		stick = finger
		origin = Vector2(clampf(at.x, RADIUS + 12.0, size.x - RADIUS - 12.0), clampf(at.y, 0.0, size.y - RADIUS - 12.0))
		knob = Vector2.ZERO
		locked = false
	else:
		fingers[finger] = at
		rig.dragging = true
	queue_redraw()


func _move(finger: int, at: Vector2, by: Vector2) -> void:
	if finger == stick:
		var pull := (at - origin) / RADIUS
		_near_lock = pull.y < -LOCK and absf(pull.x) < 0.8
		knob = pull.limit_length(1.0)
		queue_redraw()
	elif fingers.has(finger):
		if fingers.size() >= 2:
			var other: Vector2 = fingers[fingers.keys().filter(func(f: int) -> bool: return f != finger)[0]]
			rig.zoom_by(clampf(other.distance_to(fingers[finger]) / maxf(other.distance_to(at), 1.0), 0.8, 1.25))
		else:
			rig.drag(by * Options.turn, size.x)
		fingers[finger] = at


func _up(finger: int) -> void:
	if finger == stick:
		stick = -1
		locked = _near_lock
		_near_lock = false
		knob = Vector2.UP if locked else Vector2.ZERO
	fingers.erase(finger)
	rig.dragging = not fingers.is_empty()
	queue_redraw()


func _notification(what: int) -> void:
	# A call or the home button swallows the "finger up"
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT or what == NOTIFICATION_APPLICATION_PAUSED:
		var on := locked
		release()
		if on: # a locked stick needs no finger
			lock()


## As if the thumb had pushed the stick up past the ring and let go.
func lock() -> void:
	stick = -1
	knob = Vector2.UP
	locked = true
	queue_redraw()


func release() -> void:
	stick = -1
	knob = Vector2.ZERO
	locked = false
	fingers.clear()
	if rig:
		rig.dragging = false
	queue_redraw()


func _process(_delta: float) -> void:
	var keys := Vector2(
		float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A)),
		float(Input.is_physical_key_pressed(KEY_S)) - float(Input.is_physical_key_pressed(KEY_W)))
	var want := knob
	if keys != Vector2.ZERO:
		locked = false
		want = keys.normalized() * (1.0 if Input.is_physical_key_pressed(KEY_SHIFT) else 0.6)
	elif locked:
		want = Vector2.UP * 0.6 # a locked stick walks, the caravan can keep up
	if want == Vector2.ZERO and pilot.is_valid():
		rider.steer = pilot.call()
	else:
		order(want)


## Screen up means "where the camera looks".
func order(want: Vector2) -> void:
	rider.steer = Vector2(-want.y, -want.x).rotated(rig.yaw)


func _draw() -> void:
	if asleep or stick < 0 and not locked:
		return
	var ring := Kit.icon_texture("joystik_asos")
	var hand := Kit.icon_texture("joystik_dasta")
	draw_texture(ring, origin - ring.get_size() / 2.0)
	draw_texture(hand, origin + knob * RADIUS * 0.75 - hand.get_size() / 2.0)
	var lock := origin + Vector2.UP * RADIUS * LOCK
	draw_circle(lock, 24.0, Color(Kit.YELLOW if locked or _near_lock else Kit.DARK, 0.85))
	draw_texture_rect(Kit.icon_texture("tuya_qora" if locked or _near_lock else "tuya_oq"), Rect2(lock - Vector2(17, 17), Vector2(34, 34)), false)
