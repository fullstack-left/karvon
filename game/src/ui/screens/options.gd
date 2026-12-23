class_name OptionsScreen
extends Screen
## Settings of this phone.


func _build() -> void:
	var list := Kit.column([
		_slider(Loc.t("sozlama.sado"), Options.sound, 0.0, 1.0, func(v: float) -> void:
			Options.sound = v
			game.sound.set_levels()),
		_slider(Loc.t("sozlama.musiqa"), Options.music, 0.0, 1.0, func(v: float) -> void:
			Options.music = v
			game.sound.set_levels()),
		_slider(Loc.t("sozlama.kamera"), Options.turn, 0.4, 2.0, func(v: float) -> void: Options.turn = v),
		_switch(Loc.t("sozlama.qol"), Loc.t("sozlama.chap"), Loc.t("sozlama.ong"), Options.right_stick, func(on: bool) -> void: Options.right_stick = on),
		_switch(Loc.t("sozlama.fps"), Loc.t("yoq"), Loc.t("ha"), Options.fps, func(on: bool) -> void: Options.fps = on),
		Kit.button(Loc.t("mualliflar.nom"), "TugmaKul", func() -> void: game.open(CreditsScreen.new(game)), "", 60),
	], 16, BoxContainer.ALIGNMENT_CENTER)
	frame(Loc.t("sozlama.nom"), Kit.panel("PanelOq", Kit.margins(list, 60, 0, 60, 0)))


func _slider(text: String, value: float, least: float, most: float, set_to: Callable) -> Control:
	var s := HSlider.new()
	s.min_value = least
	s.max_value = most
	s.step = 0.05
	s.value = value
	s.custom_minimum_size.y = 64
	s.value_changed.connect(func(v: float) -> void:
		set_to.call(v)
		Options.save_file())
	return Kit.row([Kit.wide(Kit.label(text, "NomQora")), Kit.wide(s, 1.6)], 30)


func _switch(text: String, off: String, on: String, now: bool, set_to: Callable) -> Control:
	var both := Kit.row([], 6)
	for state: bool in [false, true]:
		var b := Kit.button(on if state else off, "TugmaKul", func() -> void:
			set_to.call(state)
			Options.save_file()
			refresh(), "", 62)
		b.toggle_mode = true
		b.set_pressed_no_signal(now == state)
		both.add_child(Kit.wide(b))
	return Kit.row([Kit.wide(Kit.label(text, "NomQora")), Kit.wide(both, 1.6)], 30)


func close() -> void:
	Options.save_file()
	super()
