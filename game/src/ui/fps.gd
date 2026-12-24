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
	label.text = "%d FPS, eng sekin kadr %d ms\n%d ming uchburchak, %d chaqiriq\nXotira %d MB. Grafika: %s%s. %s%s" % [
		roundi(fps), roundi(slowest * 1000.0),
		roundi(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1000.0),
		Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Guard.memory,
		Loc.t("sifat." + Quality.NAMES[Quality.level]).to_lower(), "-%d" % Options.eased if Options.eased > 0 else "", build,
		"\nO'tgan safar uzildi: " + Guard.crash if Guard.crash != "" else "",
	]
	frames = 0
	passed = 0.0
	slowest = 0.0

