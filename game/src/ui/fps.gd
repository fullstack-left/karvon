extends CanvasLayer
## Speed of the game in the corner: frames per second, the slowest recent
## frame, triangles and draw calls. Below, the build and the phone's chip, so
## one screenshot from a tester says everything.

const PERIOD := 0.5 # seconds between updates
const GOAL := 30.0 # docs/DUNYO.md

var label := Label.new()
var build := ""
var frames := 0
var passed := 0.0
var slowest := 0.0
var _since := 0


func _ready() -> void:
	build = "Karvon %s\n%s" % [
		ProjectSettings.get_setting("application/config/version"),
		RenderingServer.get_video_adapter_name(),
	]
	label.add_theme_font_size_override("font_size", 24)
	label.add_theme_color_override("font_outline_color", Color(0.15, 0.10, 0.05))
	label.add_theme_constant_override("outline_size", 8)
	label.position = Vector2(56, 150) # under the water flag
	label.text = build
	add_child(label)


func _process(delta: float) -> void:
	visible = Options.fps
	delta /= Engine.time_scale
	frames += 1
	passed += delta
	slowest = maxf(slowest, delta)
	if passed < PERIOD:
		return
	var fps := frames / passed
	label.modulate = Color.WHITE if fps >= GOAL else Color(1.0, 0.55, 0.45)
	label.text = "%d FPS, eng sekin kadr %d ms\n%d ming uchburchak, %d chaqiriq\nGrafika: %s. %s" % [
		roundi(fps), roundi(slowest * 1000.0),
		roundi(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1000.0),
		Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Loc.t("sifat." + Quality.NAMES[Quality.level]).to_lower(), build,
	]
	_log(fps)
	frames = 0
	passed = 0.0
	slowest = 0.0


## Test builds write to the phone's log, so a ride can be read afterwards:
##   adb logcat -s godot
func _log(fps: float) -> void:
	_since += 1
	if _since < 6:
		return
	_since = 0
	var game := get_parent() as Game
	var where := "menyu"
	if game and game.k:
		where = game.k.city if game.k.state == Karvon.State.TOWN else "%d,%d" % [game.world.rider.place.x, game.world.rider.place.y]
		if not game.windows.is_empty():
			where += " " + game.windows[-1].get_script().get_global_name()
	print("KARVON fps=%d sekin=%d uch=%d chaqiriq=%d xotira=%d sifat=%d joy=%s" % [roundi(fps), roundi(slowest * 1000.0),
			Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
			Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0, Quality.level, where])
