class_name CreditsScreen
extends Screen
## Whose work is inside. The licence of some sounds asks for these words.


func _build() -> void:
	var text := Kit.column([], 12)
	for line: String in Loc.t("mualliflar.matn").split("|"):
		text.add_child(Kit.para(line, "MatnQora"))
	frame(Loc.t("mualliflar.nom"), Kit.panel("PanelOq", Kit.scroll(text)))
