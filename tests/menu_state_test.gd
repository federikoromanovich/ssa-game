# Godot --headless --path game --script "$PWD/tests/menu_state_test.gd"
extends SceneTree

const MenuState = preload("res://ui/pause/menu_state.gd")
var failures := 0


func _init() -> void:
	var temp_dir := OS.get_environment("TMPDIR")
	if temp_dir.is_empty():
		temp_dir = "user://"
	var path := temp_dir.path_join("ssa-test-%d.cfg" % OS.get_process_id())
	var menu := MenuState.new(path)
	for section in [0, 1, 3, 4]:
		check(menu.rows(section).is_empty(), "В новой игре нет демоданных")
	check(menu.rows(2).size() == 3, "Настройки доступны до начала игры")
	menu.seed_demo()
	for section in range(5):
		var rows := menu.rows(section)
		check(rows.size() >= 3 and rows.size() <= 5, "Размер демонстрационного списка")
		for row in rows:
			for key in ["title", "value", "description", "action"]:
				check(row.get(key) is String and not row[key].is_empty(), "Пустое поле " + key)
			check(row.value.length() <= 12, "Длина значения")
			check(row.description.length() <= 125, "Длина описания")
			check(row.action.length() <= 22, "Длина действия")

	menu.activate(0, 0)
	check(menu.hp == 82 and menu.rows(0)[0].value == "×2", "Бинт добавляет HP")
	menu.activate(0, 0)
	menu.activate(0, 0)
	check(menu.hp == 100 and menu.rows(0)[0].value == "×1", "Без потери бинта при полном HP")
	menu.hp = 5
	menu.activate(0, 0)
	menu.activate(0, 0)
	check(menu.hp == 25 and menu.rows(0)[0].value == "×0", "Последний бинт тратится один раз")
	menu.activate(1, 0)
	check(menu.hp == 37 and menu.sp == 41, "Обмен SP на HP")
	menu.sp = 3
	menu.activate(1, 0)
	check(menu.hp == 37 and menu.sp == 3, "Недостаточно SP")
	menu.hp = 10
	menu.activate(1, 2)
	check(menu.hp == 10 and menu.sp == 3, "Навыком нельзя потратить последние HP")
	menu.activate(3, 0)
	menu.activate(3, 1)
	check(menu.tracked_title() == "Перед смотром", "Смена цели")
	menu.activate(3, 1)
	check(menu.tracked_title().is_empty(), "Снятие цели")
	menu.activate(4, 2)
	check(menu.partner_title() == "Бегун", "Назначение напарника")
	menu.activate(4, -1)
	menu.activate(9, 0)
	check(menu.partner_title() == "Бегун", "Устаревший индекс игнорируется")

	menu.activate(2, 0)
	menu.activate(2, 1, -1)
	menu.activate(2, 2)
	var reloaded := MenuState.new(path)
	check(reloaded.reduced_motion and not reloaded.particles, "Параметры движения записаны")
	check(reloaded.fullscreen, "Параметр режима экрана записан")
	check(reloaded.rows(0).is_empty(), "Настройки не переносят инвентарь")

	menu.activate(3, 0)
	var saved := menu.snapshot()
	menu.seed_demo()
	reloaded.activate(2, 0)
	reloaded.restore(JSON.parse_string(JSON.stringify(saved)))
	check(reloaded.hp == 10 and reloaded.sp == 3, "Загрузка показателей из JSON")
	check(reloaded.rows(0)[0].value == "×0", "Снимок хранит прежние остатки")
	check(reloaded.tracked_title() == "Письмо домой", "Цель восстановлена")
	check(reloaded.partner_title() == "Бегун", "Напарник восстановлен")
	check(not reloaded.reduced_motion and not saved.has("reduced_motion"), "Настройки вне слота")
	reloaded.restore({"hp": -1, "sp": 201, "tracked_id": "missing", "abilities": 7,
		"items": [null, {}, {"id": "meal", "title": "Обед", "description": "+5 HP",
			"count": 1, "hp": 5}]})
	check(reloaded.hp == 0 and reloaded.sp == 100, "Границы показателей")
	check(reloaded.tracked_id.is_empty() and reloaded.rows(1).is_empty(), "Нет зависшей цели")
	reloaded.activate(0, 0)
	check(reloaded.hp == 5, "Реальные данные принимаются независимо от демоданных")

	if FileAccess.file_exists(path):
		DirAccess.remove_absolute(path)
	print("menu_state_test: %d failures" % failures)
	quit(1 if failures else 0)


func check(ok: bool, message: String) -> void:
	if not ok:
		failures += 1
		push_error(message)
