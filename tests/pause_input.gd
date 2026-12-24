extends SceneTree

var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, label: String) -> void:
	if not ok:
		failures += 1
		printerr("FAIL ", label)

func press(code: Key) -> void:
	for down in [true, false]:
		var event := InputEventKey.new()
		event.keycode = code
		event.pressed = down
		root.push_input(event, true)

func click(point: Vector2, button := MOUSE_BUTTON_LEFT) -> void:
	for down in [true,false]:
		var event := InputEventMouseButton.new()
		event.button_index = button
		event.position = point
		event.pressed = down
		root.push_input(event,true)

func run() -> void:
	press(KEY_ESCAPE)
	await create_timer(0.7).timeout
	check(paused, "Esc pauses gameplay")
	var menu = root.get_node("PauseMenu")
	menu.state.seed_demo()
	press(KEY_ENTER)
	press(KEY_ENTER)
	check(menu.state.hp == 62, "Do not spend before the inventory is visible")
	await create_timer(0.39).timeout
	press(KEY_ENTER)
	check(menu.state.hp == 82, "Use first item")
	press(KEY_ESCAPE)
	check(paused, "Back from inventory stays paused")
	press(KEY_UP)
	press(KEY_ENTER)
	press(KEY_DOWN)
	await create_timer(0.39).timeout
	press(KEY_ENTER)
	check(menu.state.partner_title() == "Филин", "Wrap to brothers and choose second")
	press(KEY_ESCAPE)
	press(KEY_ESCAPE)
	await create_timer(0.35).timeout
	check(not paused, "Esc resumes gameplay")
	var data := {}
	menu.save_to_state(data)
	menu.load_from_state({})
	check(menu.state.partner_title().is_empty(), "No cross-slot transfer for old saves")
	menu.load_from_state(data)
	check(menu.state.partner_title() == "Филин" and menu.state.hp == 82, "Restore saved menu state")
	paused = true
	press(KEY_ESCAPE)
	check(not menu.visible, "Do not take ownership of an external pause")
	paused = false
	press(KEY_ESCAPE)
	await create_timer(0.7).timeout
	click(Vector2(895,555))
	await create_timer(0.4).timeout
	click(Vector2(966,283))
	check(menu.state.tracked_title() == "Письмо домой", "Select quest with mouse")
	click(Vector2.ZERO,MOUSE_BUTTON_RIGHT)
	await create_timer(0.42).timeout
	click(Vector2(1130,324))
	await create_timer(0.4).timeout
	click(Vector2(890,567))
	check(menu.state.hp == 94 and menu.state.sp == 41, "Apply ability via action button")
	press(KEY_ESCAPE)
	press(KEY_ESCAPE)
	await create_timer(0.35).timeout
	check(not paused, "Mouse navigation followed by closing")
	print("Pause controls: ", failures, " failures")
	quit(failures)
