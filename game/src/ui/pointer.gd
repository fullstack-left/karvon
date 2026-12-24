class_name Pointer
extends Control
## Points to the nearest place an errand leads to: an arrow that turns with the
## camera and the metres that are left. Three stones over a treasure are not
## pointed at; one only feels that they are near.

const FAR := 1500.0
const WARM := 170.0

var game: Game
var _felt := {} # job -> told already


func _init(owner_game: Game) -> void:
	game = owner_game
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2(200, 84)
	size = custom_minimum_size


func _process(_delta: float) -> void:
	if is_visible_in_tree() and Engine.get_process_frames() % 3 == 0:
		queue_redraw()


func _draw() -> void:
	if game.k == null or game.k.state != Karvon.State.ROAD:
		return
	var here := game.world.rider.place
	var best := Vector2.INF
	var least := FAR
	for s: Array in game.world.spots.known:
		var far: float = here.distance_to(s[2])
		if s[0].kind == "xazina":
			if far < WARM and not _felt.has(s[0].id):
				_felt[s[0].id] = true
				game.hud.note(Loc.t("taxta.yaqin"), "xarita")
		elif far < least:
			least = far
			best = s[2]
	if best == Vector2.INF:
		return
	var eye := -game.world.rig.camera.global_basis.z
	var turn := angle_difference(Vector2(eye.x, -eye.z).angle(), (best - here).angle())
	draw_style_box(Kit.theme().get_stylebox("panel", "Yorliq"), Rect2(34, 18, 160, 46))
	draw_circle(Vector2(40, 41), 36.0, Kit.LIGHT)
	draw_circle(Vector2(40, 41), 32.0, Kit.RED)
	draw_set_transform(Vector2(40, 41), -turn)
	draw_colored_polygon(PackedVector2Array([Vector2(0, -25), Vector2(16, 15), Vector2(0, 6), Vector2(-16, 15)]), Kit.LIGHT)
	draw_set_transform(Vector2.ZERO)
	draw_string(Kit.theme().default_font, Vector2(84, 50), Loc.t("taxta.metr", {"n": roundi(least / 10.0) * 10}), HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Kit.LIGHT)
