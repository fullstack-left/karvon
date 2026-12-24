class_name Loc
extends RefCounted
## Every word of the game in the chosen language. The source is Uzbek: words of
## the interface by key in data/ui.json, everything else (talks, quests, names)
## in the data itself. data/til/<language>.json holds the translations: "ui" by
## key, "gap" by the Uzbek text, "shakl" the forms of names.
##   Loc.t("bozor.olish", {"n": 15})
##   {n}            the value
##   {n|day|days}   the word that fits the number
##   {shahar:ga}    the name in another form, see "shakl"
## Texts are typed with a plain apostrophe; the screen gets the real letters.

const NAMES := {"uz": "O'zbekcha", "ru": "Русский", "en": "English"}
## Fields of the data that are read by people. Everything else with a space in
## it is a text too; a single word may be an id.
const WORDS := ["name", "role", "a", "label", "nom", "text", "q", "title", "hint", "opens", "levels"]
const NEAR := ["ru", "be", "kk", "ky", "tg", "tk", "az", "hy"] # phones where Russian is closer than English

static var language := "uz"
static var _words: Dictionary = {} # of the interface
static var _uzbek: Dictionary = {}
static var _texts: Dictionary = {} # Uzbek text -> translation
static var _forms: Dictionary = {} # name in small letters -> {form: text}
static var _slot := RegEx.create_from_string("\\{([^{}|:]+)((?:\\|[^{}]*)|(?::\\w+))?\\}")


## What this phone speaks, for the first start.
static func native() -> String:
	var where := OS.get_locale()
	if where.begins_with("uz") or where.contains("_UZ"):
		return "uz"
	return "ru" if OS.get_locale_language() in NEAR else "en"


static func use(new_language: String) -> void:
	language = new_language if new_language in NAMES else "uz"
	_uzbek = read("res://data/ui.json").uz
	_words = _uzbek
	_texts = {}
	_forms = {}
	if language != "uz":
		var book := read("res://data/til/%s.json" % language)
		_words = book.ui
		_texts = book.gap
		for name: String in book.shakl:
			_forms[name.to_lower()] = book.shakl[name]


static func read(path: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(path))


## Puts the texts of `fresh` (Uzbek data as it was read) into `into`, the same
## data in use, in the chosen language. Works in the middle of a journey too.
static func put(into: Variant, fresh: Variant, field := "") -> void:
	for key: Variant in (fresh.keys() if fresh is Dictionary else range(fresh.size())):
		var name: String = key if key is String else field
		var from: Variant = fresh[key]
		if from is Dictionary or from is Array:
			put(into[key], from, name)
		elif from is String and (name in WORDS or " " in from):
			into[key] = _texts.get(from, from)


static func t(key: String, with: Dictionary = {}) -> String:
	if _words.is_empty():
		use(language)
	var text: String = _words.get(key, _uzbek.get(key, ""))
	if text == "":
		push_error("matn yo'q: " + key)
		return key
	return letters(fill(text, with))


## Puts values into the slots of a text.
static func fill(text: String, with: Dictionary) -> String:
	var out := ""
	var from := 0
	for slot in _slot.search_all(text):
		out += text.substr(from, slot.get_start() - from)
		from = slot.get_end()
		if not with.has(slot.get_string(1)):
			out += slot.get_string()
			continue
		var value := str(with[slot.get_string(1)])
		var more := slot.get_string(2)
		if more.begins_with("|"):
			var words := more.substr(1).split("|")
			value = words[mini(_which(value), words.size() - 1)]
		elif more != "":
			value = _forms.get(value.to_lower(), {}).get(more.substr(1), value)
			if out == "" or out.ends_with(". "):
				value = value.left(1).to_upper() + value.substr(1)
		out += value
	return out + text.substr(from)


## 1 day, 2 days; Russian has three such forms.
static func _which(number_text: String) -> int:
	var digits := ""
	for c in number_text:
		if c.is_valid_int():
			digits += c
	var n := int(digits)
	if language != "ru":
		return 0 if n == 1 else 1
	if n % 100 in [11, 12, 13, 14]:
		return 2
	return 0 if n % 10 == 1 else (1 if n % 10 in [2, 3, 4] else 2)


## o' and g' become oʻ and gʻ, every other apostrophe the soft one.
static func letters(text: String) -> String:
	if language != "uz":
		return text.replace("'", "’")
	for pair: Array in [["o'", "oʻ"], ["O'", "Oʻ"], ["g'", "gʻ"], ["G'", "Gʻ"], ["'", "ʼ"]]:
		text = text.replace(pair[0], pair[1])
	return text


## 14800 -> "14 800"
static func number(n: int) -> String:
	var digits := str(absi(n))
	var gap := "," if language == "en" else " "
	var out := ""
	while digits.length() > 3:
		out = gap + digits.right(3) + out
		digits = digits.left(-3)
	return ("−" if n < 0 else "") + digits + out


static func signed(n: int) -> String:
	return ("+" if n > 0 else "") + number(n)
