class_name Nudge
extends Control
## The first trip without a lesson: the one thing to press now is lit up, and
## nothing is explained. When the paper is sold in Buxoro it is over for good.
## The node itself is the light; it hangs on the button it is about.

const QUEST := "1.1"
const GROUP := "yonadi"

var _time := 0.0


## What the first trip is waiting for: "ol" to buy, "yol" to ride, "sot" to sell, "" for nothing.
static func want(k: Karvon) -> String:
	if k == null or k.state != Karvon.State.TOWN or not k.quests.has(QUEST) or Story.is_done(k, QUEST):
		return ""
	var goal: Dictionary = k.world.story.quests[QUEST].wait.sold
	if k.city == goal.city:
		return "sot" if k.cargo[goal.good] > 0 else "yol" # robbed on the way: back for more paper
	if lacks(k) == 0:
		return "yol"
	if Market.in_stock(k, goal.good) and k.has_room(goal.good) and Market.affordable(k, goal.good) > 0:
		return "ol"
	return "yol" if k.cargo[goal.good] > 0 else ""


## So many more are needed for the buyer in Buxoro.
static func lacks(k: Karvon) -> int:
	var goal: Dictionary = k.world.story.quests[QUEST].wait.sold
	return maxi(0, int(goal.units) - int(k.quests[QUEST].have) - k.cargo[goal.good])


static func good(k: Karvon) -> String:
	return k.world.story.quests[QUEST].wait.sold.good


## Where to ride: to the buyer, or back to where the paper is sold when there is none left.
static func town(k: Karvon) -> String:
	var quest: Dictionary = k.world.story.quests[QUEST]
	return quest.place if k.city == quest.wait.sold.city else quest.wait.sold.city


## Lights up `node`. Returns it, so that a window can go on building.
static func light(node: Control, on := true) -> Control:
	if on:
		var n := Nudge.new()
		node.add_child(n)
		n.set_anchors_preset(Control.PRESET_FULL_RECT)
	return node


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_to_group(GROUP)
	z_index = 2


func _process(delta: float) -> void:
	_time += delta / Engine.time_scale
	queue_redraw()


## A rope of light round the button, and the guiding star at its corner.
func _draw() -> void:
	var beat := 0.5 + 0.5 * sin(_time * 4.2)
	for i in 3:
		var s := StyleBoxFlat.new()
		s.draw_center = false
		s.border_color = Color(1.0, 0.86, 0.42, [0.95, 0.42, 0.18][i] * (0.55 + 0.45 * beat))
		s.set_border_width_all([5, 6, 8][i])
		s.set_corner_radius_all(18 + i * 5)
		draw_style_box(s, Rect2(Vector2.ZERO, size).grow(3.0 + i * 5.0 + beat * 2.0))
	star(self, Vector2(size.x - 4.0, 4.0), 17.0 + 6.0 * beat, _time * 0.5)


## Temirqoziq, four long rays and four short ones.
static func star(on: CanvasItem, at: Vector2, big: float, turn := 0.0) -> void:
	var p := PackedVector2Array()
	for i in 16:
		var far: float = [1.0, 0.24, 0.46, 0.24][i % 4]
		p.append(at + Vector2.from_angle(TAU * i / 16.0 + sin(turn) * 0.16) * big * far)
	on.draw_colored_polygon(p, Color("#FFF3C8"))
	on.draw_polyline(p + PackedVector2Array([p[0]]), Color("#C98A1E"), 2.0, true)
