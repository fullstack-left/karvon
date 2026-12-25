class_name RaceScreen
extends Screen
## Over the race: which torch, which place, the time; an arrow to the next.

var race: Race
var _said := ""


func _init(owner_game: Game, what: Race) -> void:
	super(owner_game)
	race = what
	in_the_open = true
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _build() -> void:
	var out := Kit.small(Kit.button(Loc.t("birga.chiqish"), "TugmaKul", back, "", 64), 21)
	add_child(out)
	out.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	out.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	out.position += Vector2(-18 - game.safe.y, 14)


func back() -> void:
	game.open(ConfirmScreen.new(game, Loc.t("birga.chiqish_izoh"), Loc.t("birga.chiqish"), func() -> void:
		Party.now.leave()
		game.menu()))


func _process(_delta: float) -> void:
	queue_redraw()


func _draw() -> void:
	if not is_instance_valid(race) or race.runners.is_empty():
		return
	var me: Dictionary = race.runners[race.my]
	var camera := game.world.rig.camera
	for id: int in race.runners:
		if id != race.my:
			var over: Vector3 = race.runners[id].node.position + Vector3.UP * 3.1
			if not camera.is_position_behind(over) and camera.position.distance_to(over) < 160.0:
				_text(camera.unproject_position(over), race.runners[id].name, 22)
	_text(Vector2(size.x / 2.0, 54), "%d / %d" % [race.rank(race.my), race.runners.size()], 46)
	_text(Vector2(size.x / 2.0, 90), Loc.t("birga.mashala", {"a": me.gate, "b": race.last()}), 24)
	if race.clock < 0.0:
		_text(size / 2.0, str(ceili(-race.clock)), 120)
	elif race.clock < 1.0:
		_text(size / 2.0, Loc.t("birga.ket"), 90)
	elif me.time >= 0.0:
		_text(size / 2.0, Loc.t("birga.marra", {"n": race.rank(race.my), "s": snappedf(me.time, 0.1)}), 44)
	else:
		_arrow(race.spec.gates[mini(me.gate + 1, race.last())], camera)


func _arrow(to: Vector2, camera: Camera3D) -> void:
	var eye := -camera.global_basis.z
	var here := game.world.rider.place
	var turn := angle_difference(Vector2(eye.x, -eye.z).angle(), (to - here).angle())
	var at := Vector2(size.x / 2.0, 138)
	draw_circle(at, 30.0, Kit.LIGHT)
	draw_circle(at, 27.0, Kit.RED)
	draw_set_transform(at, -turn)
	draw_colored_polygon(PackedVector2Array([Vector2(0, -21), Vector2(14, 13), Vector2(0, 5), Vector2(-14, 13)]), Kit.LIGHT)
	draw_set_transform(Vector2.ZERO)
	_text(at + Vector2(84, 8), Loc.t("taxta.metr", {"n": roundi(here.distance_to(to))}), 24)


func _text(at: Vector2, words: String, big: int) -> void:
	var font: Font = Kit.theme().get_font("font", "Nom")
	var wide := font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, big).x
	draw_string_outline(font, at - Vector2(wide / 2.0, 0), words, HORIZONTAL_ALIGNMENT_LEFT, -1, big, 8, Kit.DARK)
	draw_string(font, at - Vector2(wide / 2.0, 0), words, HORIZONTAL_ALIGNMENT_LEFT, -1, big, Kit.LIGHT)
