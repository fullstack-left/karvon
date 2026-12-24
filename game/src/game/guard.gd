class_name Guard
extends Node
## Watches the device while the game runs. If the picture is too heavy it takes
## off the dearest things one by one, without asking and without a restart. It
## also keeps a line about the last seconds: after a crash the settings show
## where it happened.

const FILE := "user://oxirgi.txt"
const POOR := 25.0 # frames per second
const PATIENCE := 7 # seconds in a row
const GROWTH := 900 # megabytes over the quiet beginning

static var memory := 0 # megabytes the game holds, 0 if the system does not tell
static var crash := "" # how the last run ended, "" if it ended well
static var _started := false # a change of quality makes the world anew, that is no new run

var game: Game
var _frames := 0
var _passed := 0.0
var _poor := 0
var _seconds := 0
var _first := 0


func _init(owner_game: Game) -> void:
	game = owner_game


func _ready() -> void:
	if FileAccess.file_exists(FILE) and not _started:
		crash = FileAccess.get_file_as_string(FILE).strip_edges()
	_started = true
	ease_to(Options.eased)


func _process(delta: float) -> void:
	_frames += 1
	_passed += delta / Engine.time_scale
	if _passed < 1.0:
		return
	var fps := _frames / _passed
	_frames = 0
	_passed = 0.0
	_seconds += 1
	if _seconds % 5 == 0:
		memory = _measure()
		if _seconds == 30:
			_first = memory
		elif _first > 0 and memory > _first + GROWTH and Options.eased == 0:
			ease_to(1)
	_note(fps)
	_poor = _poor + 1 if fps < POOR and _seconds > 8 else 0
	if _poor >= PATIENCE and Options.eased < 3 and Options.quality < 0:
		_poor = 0
		ease_to(Options.eased + 1)


## 0 as the table says, 1 without smooth edges, 2 without the shadow map,
## 3 with fewer pixels in the land (the windows stay sharp).
func ease_to(step: int) -> void:
	if step != Options.eased:
		Options.eased = step
		Options.save_file()
	var screen := get_viewport()
	screen.msaa_3d = Quality.of("msaa") if step < 1 else Viewport.MSAA_DISABLED
	screen.scaling_3d_scale = 1.0 if step < 3 else 0.75
	game.world.heaven.light.shadow_enabled = Quality.of("shadow_size") > 0 and step < 2


## /proc is open to the app itself on Android and Linux.
static func _measure() -> int:
	var file := FileAccess.open("/proc/self/status", FileAccess.READ)
	if file == null:
		return 0
	while not file.eof_reached():
		var line := file.get_line()
		if line.begins_with("VmRSS"):
			return int(line.to_int() / 1024.0)
	return 0


func where() -> String:
	if game.k == null:
		return "menyu"
	var place: String = game.k.city if game.k.state == Karvon.State.TOWN else "%d,%d" % [game.world.rider.place.x, game.world.rider.place.y]
	return place + (" " + game.windows[-1].get_script().get_global_name() if not game.windows.is_empty() else "")


func _note(fps: float) -> void:
	var line := "%s, %d-soniya, %d FPS, xotira %d MB, video %d MB, daraja %d.%d" % [where(), _seconds, roundi(fps), memory,
			Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0, Quality.level, Options.eased]
	if _seconds % 3 == 0:
		var file := FileAccess.open(FILE, FileAccess.WRITE)
		if file:
			file.store_string(line)


func _notification(what: int) -> void:
	if what in [NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_WM_CLOSE_REQUEST, NOTIFICATION_EXIT_TREE] and FileAccess.file_exists(FILE):
		DirAccess.remove_absolute(FILE) # ended as it should
