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
		_quality(),
		_language(),
		_about(),
	], 10, BoxContainer.ALIGNMENT_CENTER)
	var credits := Kit.button(Loc.t("mualliflar.nom"), "TugmaNil", func() -> void: game.open(CreditsScreen.new(game)), "", 62)
	frame(Loc.t("sozlama.nom"), Kit.panel("PanelOq", Kit.margins(list, 60, 0, 60, 0)), [credits])


## For whoever looks after the game: one line, and how the last run broke off.
func _about() -> Control:
	var text := "Karvon %s, %s" % [ProjectSettings.get_setting("application/config/version"), RenderingServer.get_video_adapter_name()]
	if Guard.crash != "":
		text += ". " + Loc.t("sozlama.uzildi", {"qayerda": Guard.crash})
	var l := Kit.small(Kit.para(text, "IzohQora"), 17) as Label
	l.modulate.a = 0.7
	return l


## Automatic, light, good, high. The browser and phones cannot draw the high one.
func _quality() -> Control:
	var row := Kit.row([], 6)
	for level: int in [-1, 0, 1, 2]:
		if level == 2 and RenderingServer.get_current_rendering_method() != "forward_plus":
			continue
		var b := Kit.button(Loc.t("sifat.%s" % (["ozi"] + Quality.NAMES)[level + 1]), "TugmaKul", func() -> void:
			if Options.quality == level:
				refresh()
				return
			Options.quality = level
			Options.eased = 0
			Options.save_file()
			game.rebuild(), "", 62)
		b.toggle_mode = true
		b.set_pressed_no_signal(Options.quality == level)
		row.add_child(Kit.wide(b))
	return Kit.row([Kit.wide(Kit.label(Loc.t("sifat.nom"), "NomQora")), Kit.wide(row, 1.6)], 30)


## The names stand in their own language, so everybody finds his.
func _language() -> Control:
	var row := Kit.row([], 6)
	for name: String in Loc.NAMES:
		var b := Kit.button("", "TugmaKul", func() -> void: Options.choose_language(game, name), "", 62)
		b.text = Loc.NAMES[name].replace("'", "ʻ")
		b.toggle_mode = true
		b.set_pressed_no_signal(Loc.language == name)
		row.add_child(Kit.wide(b))
	return Kit.row([Kit.wide(Kit.label(Loc.t("sozlama.til"), "NomQora")), Kit.wide(row, 1.6)], 30)


func _slider(text: String, value: float, least: float, most: float, set_to: Callable) -> Control:
	var s := HSlider.new()
	s.min_value = least
	s.max_value = most
	s.step = 0.05
	s.value = value
	s.custom_minimum_size.y = 54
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
