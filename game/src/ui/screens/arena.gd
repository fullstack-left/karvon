class_name ArenaScreen
extends BattleScreen
## The same fingers as in every battle, but the others play on while one looks
## at the menu, and over the top stands how it goes: the wave, or the time and
## the bales.


func _build() -> void:
	super()
	_order.visible = false
	_time = CHANCE
	_out.text = "II"
	(_rest.find_children("*", "Label", true, false)[0] as Label).text = Loc.t("birga.toxtamaydi")
	(_rest.find_children("*", "Label", true, false)[-1] as Label).text = Loc.t("birga.chiqish_izoh")


func _give_up() -> void:
	Party.now.leave()
	game.menu()


func _process(delta: float) -> void:
	if _rest.visible:
		battle.captain.stick = Vector2.ZERO
		battle.captain.shield = false
		battle.tick(minf(delta, 0.05))
		_look(delta)
		queue_redraw()
		return
	super(delta)


func _notification(_what: int) -> void:
	pass # nobody can stop the time for all


func _bars() -> void:
	super()
	var camera := game.world.rig.camera
	for f in battle.ours + battle.theirs:
		if f.name == "" or f == battle.hero or f.state == Fighter.GONE:
			continue
		var over := f.node().position + Vector3.UP * 2.35
		if not camera.is_position_behind(over):
			_text(camera.unproject_position(over), f.name, 22)


func _top() -> void:
	var a := battle as Arena
	var left := 24.0 + game.safe.x
	draw_texture_rect(_pics.karvonboshi if not a.hero.enemy else _pics.odamlar, Rect2(left, 12, 78, 78), false)
	draw_rect(Rect2(left + 84, 30, 286, 28), Color(Kit.DARK, 0.8))
	var part := maxf(0.0, a.hero.hp / a.hero.most)
	draw_rect(Rect2(left + 88, 34, 278.0 * part, 20), Color("#62C46B") if part > 0.35 else Color("#E8443A"))
	for i in a.packs.size():
		var tone := Color.WHITE if a.packs[i] == 0 else (Kit.YELLOW if a.packs[i] == 1 else Color(0.25, 0.2, 0.3, 0.8))
		draw_texture_rect(Kit.icon_texture("tuya_oq"), Rect2(left + 88 + i * 46, 62, 40, 40), false, tone)
	var words := Loc.t("birga.tolqin", {"n": a.wave}) if not a.versus else "%d:%02d" % [int(a.clock) / 60, int(a.clock) % 60]
	_text(Vector2(size.x / 2.0, 58), words, 42)
	if a.versus:
		_text(Vector2(size.x / 2.0, 92), Loc.t("birga.sen_qaroqchi" if a.hero.enemy else "birga.sen_soqchi"), 24)
	if not a.hero.alive():
		_text(size / 2.0, Loc.t("birga.kut"), 34)
