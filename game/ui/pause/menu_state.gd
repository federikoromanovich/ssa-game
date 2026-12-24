extends RefCounted

enum { ITEMS, ABILITIES, SETTINGS, QUESTS, BROTHERS }
const SECTIONS := ["items", "abilities", "settings", "quests", "brothers"]
const OPTIONS := ["reduced_motion", "particles", "fullscreen"]

var hp := 100:
	set(value):
		hp = clampi(value, 0, 100)
var sp := 100:
	set(value):
		sp = clampi(value, 0, 100)
var tracked_id := ""
var partner_id := ""
var reduced_motion := false
var particles := true
var fullscreen := false

var _config_path: String
var _entries := {"items": [], "abilities": [], "quests": [], "brothers": []}


func _init(config_path: String = "user://ssa_menu.cfg") -> void:
	_config_path = config_path
	fullscreen = DisplayServer.window_get_mode() in [
		DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN,
	]
	var config := ConfigFile.new()
	if config.load(_config_path) == OK:
		for key in OPTIONS:
			var value: Variant = config.get_value("menu", key, get(key))
			if value is bool:
				set(key, value)
		_apply_display()


func _apply_display() -> void:
	if DisplayServer.get_name() == "headless":
		return
	var mode := DisplayServer.WINDOW_MODE_FULLSCREEN if fullscreen else DisplayServer.WINDOW_MODE_WINDOWED
	DisplayServer.window_set_mode(mode)


func _toggle(index: int) -> String:
	if index >= OPTIONS.size():
		return ""
	var key: String = OPTIONS[index]
	set(key, not get(key))
	if key == "fullscreen":
		_apply_display()
	var config := ConfigFile.new()
	for option in OPTIONS:
		config.set_value("menu", option, get(option))
	if config.save(_config_path) != OK:
		return "Не удалось сохранить"
	return "Включено" if get(key) else "Выключено"


## Вызывается только из демонстрационной сцены.
func seed_demo() -> void:
	restore({
		"hp": 62,
		"sp": 47,
		"items": [
			{"id": "bandage", "title": "Бинт", "count": 3, "hp": 20,
				"description": "Перевязать ссадины. Восстанавливает 20 HP."},
			{"id": "water", "title": "Фляга", "count": 2, "sp": 25,
				"description": "Сделать глоток прохладной воды. Восстанавливает 25 SP."},
			{"id": "ration", "title": "Сухпаёк", "count": 1, "hp": 30, "sp": 15,
				"description": "Перекусить на привале. Восстанавливает 30 HP и 15 SP."},
		],
		"abilities": [
			{"id": "breath", "title": "Ровный вдох", "hp": 12, "sp": -6,
				"description": "Выравнять дыхание после пробежки. Восстанавливает 12 HP за 6 SP."},
			{"id": "aid", "title": "Первая помощь", "hp": 40, "sp": -18,
				"description": "Заняться травмой в перерыве. Восстанавливает 40 HP за 18 SP."},
			{"id": "reserve", "title": "Второе дыхание", "hp": -10, "sp": 15,
				"description": "Собраться с силами. Восстанавливает 15 SP за 10 HP."},
		],
		"quests": [
			{"id": "mail", "title": "Письмо домой",
				"description": "Купить конверт в киоске и успеть к отправке вечерней почты."},
			{"id": "uniform", "title": "Перед смотром",
				"description": "Зайти в кладовую за нитками и пришить пуговицу к куртке."},
			{"id": "race", "title": "Эстафета",
				"description": "Найти напарника и записаться на забег у стадиона."},
		],
		"brothers": [
			{"id": "pilot", "title": "Пилот",
				"description": "Связист. Может починить старую рацию с закрытыми глазами."},
			{"id": "owl", "title": "Филин",
				"description": "Дежурный по роте. Знает, у кого достать чай после отбоя."},
			{"id": "runner", "title": "Бегун",
				"description": "Легкоатлет. Всегда возвращается за теми, кто отстал на пробежке."},
		],
	})


func rows(section: int) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if section < 0 or section >= SECTIONS.size():
		return result
	if section == SETTINGS:
		return [
			_option("Меньше движения", reduced_motion, "Сократить анимации меню."),
			_option("Частицы", particles, "Показывать фоновые частицы в меню."),
			_option("Полный экран", fullscreen, "Развернуть игру на весь экран."),
		]
	for entry: Dictionary in _entries[SECTIONS[section]]:
		var row := {"title": entry.title, "description": entry.description, "action": "", "value": ""}
		match section:
			ITEMS:
				row.value = "×%d" % entry.count
				row.action = "Использовать" if entry.count > 0 else "Нет в запасе"
			ABILITIES:
				row.value = "%d SP" % -entry.sp if entry.sp < 0 else "%d HP" % -entry.hp
				row.action = "Применить"
			QUESTS:
				row.value = "Цель" if tracked_id == entry.id else "Открыт"
				row.action = "Снять метку" if tracked_id == entry.id else "Отслеживать"
			BROTHERS:
				row.value = "В паре" if partner_id == entry.id else "Свободен"
				row.action = "Разойтись" if partner_id == entry.id else "Взять в пару"
		result.append(row)
	return result


func _option(title: String, enabled: bool, description: String) -> Dictionary:
	return {
		"title": title, "description": description,
		"value": "Вкл" if enabled else "Выкл",
		"action": "Выключить" if enabled else "Включить",
	}


func activate(section: int, index: int, _direction: int = 1) -> String:
	if section < 0 or section >= SECTIONS.size() or index < 0:
		return ""
	if section == SETTINGS:
		return _toggle(index)
	var entries: Array = _entries[SECTIONS[section]]
	if index >= entries.size():
		return ""
	var entry: Dictionary = entries[index]
	match section:
		QUESTS:
			tracked_id = "" if tracked_id == entry.id else entry.id
			return "Метка снята" if tracked_id.is_empty() else "Цель отмечена"
		BROTHERS:
			partner_id = "" if partner_id == entry.id else entry.id
			return "Теперь один" if partner_id.is_empty() else "Напарник выбран"
		ITEMS:
			if entry.count <= 0:
				return "Нет в запасе"

	var gain_hp: int = entry.get("hp", 0)
	var gain_sp: int = entry.get("sp", 0)
	if gain_hp < 0 and hp + gain_hp < 1:
		return "Не хватает HP"
	if sp + gain_sp < 0:
		return "Не хватает SP"
	gain_hp = mini(gain_hp, 100 - hp)
	gain_sp = mini(gain_sp, 100 - sp)
	if gain_hp <= 0 and gain_sp <= 0:
		return "Запас уже полон"
	hp += gain_hp
	sp += gain_sp
	if section == ITEMS:
		entry.count -= 1
	var changes := PackedStringArray()
	if gain_hp != 0:
		changes.append("%+d HP" % gain_hp)
	if gain_sp != 0:
		changes.append("%+d SP" % gain_sp)
	return "   ".join(changes)


func tracked_title() -> String:
	return _title(_entries.quests, tracked_id)


func partner_title() -> String:
	return _title(_entries.brothers, partner_id)


func _title(entries: Array, id: String) -> String:
	for entry: Dictionary in entries:
		if entry.id == id:
			return entry.title
	return ""


## Отдельная копия для записи в SaveManager. Настройки общие для всех слотов.
func snapshot() -> Dictionary:
	var data := _entries.duplicate(true)
	data.merge({"hp": hp, "sp": sp, "tracked_id": tracked_id, "partner_id": partner_id})
	return data


## Полностью заменяет игровые данные. Тот же формат подходит для новой партии
## и для JSON из сохранения. Пример записей приведён в seed_demo().
func restore(data: Dictionary) -> void:
	hp = _number(data.get("hp"), 100)
	sp = _number(data.get("sp"), 100)
	for key in _entries:
		var entries: Array[Dictionary] = []
		var source: Variant = data.get(key)
		if source is Array:
			for entry in source:
				if not entry is Dictionary:
					continue
				var record := _record(key, entry)
				if not record.is_empty() and _title(entries, record.id).is_empty():
					entries.append(record)
		_entries[key] = entries
	tracked_id = str(data.get("tracked_id", ""))
	partner_id = str(data.get("partner_id", ""))
	if tracked_title().is_empty():
		tracked_id = ""
	if partner_title().is_empty():
		partner_id = ""


func _number(value: Variant, fallback: int = 0) -> int:
	return int(value) if value is int or value is float else fallback


func _record(key: String, entry: Dictionary) -> Dictionary:
	var record := {}
	for field in ["id", "title", "description"]:
		if not entry.get(field) is String or entry[field].strip_edges().is_empty():
			return {}
		record[field] = entry[field].strip_edges()
	record.description = record.description.left(125)
	if key == "items":
		record.count = clampi(_number(entry.get("count")), 0, 999999)
		record.hp = clampi(_number(entry.get("hp")), 0, 100)
		record.sp = clampi(_number(entry.get("sp")), 0, 100)
		if record.hp + record.sp == 0:
			return {}
	elif key == "abilities":
		record.hp = clampi(_number(entry.get("hp")), -100, 100)
		record.sp = clampi(_number(entry.get("sp")), -100, 100)
		if record.hp * record.sp >= 0:
			return {}
	return record
