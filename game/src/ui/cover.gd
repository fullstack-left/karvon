class_name Cover
extends ColorRect
## The ground of a window that hides the whole screen. While one is seen, the
## land behind it is neither moved nor drawn: the phone rests as long as the
## player counts his money.

static var _seen := {} # those on the screen now


func _init(paint: Color) -> void:
	color = paint
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _notification(what: int) -> void:
	if what == NOTIFICATION_EXIT_TREE:
		_seen.erase(get_instance_id())
	elif (what == NOTIFICATION_VISIBILITY_CHANGED or what == NOTIFICATION_ENTER_TREE) and is_inside_tree():
		if is_visible_in_tree():
			_seen[get_instance_id()] = true
		else:
			_seen.erase(get_instance_id())
	else:
		return
	get_viewport().disable_3d = not _seen.is_empty()
