class_name PauseScreen
extends Screen
## The stop on the way: go on, settings, main menu.


func _build() -> void:
	var shade := ColorRect.new()
	shade.color = Color(0.09, 0.05, 0.12, 0.6)
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(shade)
	var list := Kit.column([
		Kit.label(Loc.t("tanaffus"), "SarlavhaQora", HORIZONTAL_ALIGNMENT_CENTER),
		Kit.button(Loc.t("davom"), "", close, "tuya_oq", 84),
		Kit.button(Loc.t("shahar.kundalik"), "TugmaNil", func() -> void: game.open(JournalScreen.new(game)), "", 76),
		Kit.button(Loc.t("sozlama.nom"), "TugmaNil", func() -> void: game.open(OptionsScreen.new(game)), "", 76),
		Kit.button(Loc.t("menyuga"), "TugmaKul", func() -> void:
			game.save()
			game.leave_game(), "", 76)], 10)
	list.custom_minimum_size.x = 420
	var middle := CenterContainer.new()
	middle.set_anchors_preset(Control.PRESET_FULL_RECT)
	middle.add_child(Kit.panel("PanelOq", list))
	add_child(middle)
