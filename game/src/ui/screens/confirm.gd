class_name ConfirmScreen
extends Screen
## One question, yes or no.

var question := ""
var yes := ""
var action := Callable()


func _init(owner_game: Game, what: String, word: String, press: Callable) -> void:
	super(owner_game)
	question = what
	yes = word
	action = press


func _build() -> void:
	var shade := ColorRect.new()
	shade.color = Color(0.09, 0.05, 0.12, 0.6)
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(shade)
	var text := Kit.para(question, "MatnQora", 560)
	var middle := CenterContainer.new()
	middle.set_anchors_preset(Control.PRESET_FULL_RECT)
	middle.add_child(Kit.panel("PanelOq", Kit.column([text, Kit.row([
		Kit.wide(Kit.button(Loc.t("yoq"), "TugmaKul", close)),
		Kit.wide(Kit.button(yes, "", func() -> void:
			close()
			action.call()))], 12)], 18)))
	add_child(middle)
