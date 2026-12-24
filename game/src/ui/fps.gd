extends CanvasLayer
## Frames per second, small, in the upper corner. It can be put out in the
## settings; everything else a tester may ask for is in Options.

const PERIOD := 0.5 # seconds between updates
const GOAL := 30.0 # docs/DUNYO.md

var label := Label.new()
var frames := 0
var passed := 0.0


func _ready() -> void:
	label.add_theme_font_size_override("font_size", 17)
	label.add_theme_color_override("font_outline_color", Color(0.15, 0.10, 0.05))
	label.add_theme_constant_override("outline_size", 5)
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(label)


func _process(delta: float) -> void:
	visible = Options.fps
	frames += 1
	passed += delta / Engine.time_scale
	if passed < PERIOD:
		return
	var fps := frames / passed
	label.position = Vector2(10 + (get_parent() as Game).safe.x, -1)
	label.modulate = Color.WHITE if fps >= GOAL else Color(1.0, 0.55, 0.45)
	label.text = "%d FPS" % roundi(fps)
	frames = 0
	passed = 0.0
