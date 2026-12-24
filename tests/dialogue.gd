extends SceneTree

var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, message: String) -> void:
	if not ok:
		failures += 1
		printerr("FAIL ", message)

func press(key: Key) -> void:
	for down in [true, false]:
		var e := InputEventKey.new()
		e.pressed = down
		e.keycode = key
		root.push_input(e,true)

func run() -> void:
	var scene = load("res://ui/dialogue/conversation.tscn")
	if scene == null:
		quit(1)
		return
	var dialogue = scene.instantiate()
	root.add_child(dialogue)
	check(is_instance_valid(dialogue.view), "Bubble renderer loads")
	await create_timer(1.2).timeout
	for i in 3:
		check(dialogue.history.size() == 1, "The conversation starts with one line")
		press(KEY_ENTER)
		press(KEY_ENTER)
		check(dialogue.choosing, "Wait for a player reply")
		for n in i:
			press(KEY_DOWN)
		press(KEY_ENTER)
		check(dialogue.history.size() == 4, "Both speakers in history")
		check(dialogue.history.back().text.contains(["Снимай","чате","спросит"][i]), "Distinct reaction")
		press(KEY_ENTER)
		check(dialogue.ended, "Conversation ends")
		press(KEY_ENTER)
		await create_timer(1.2).timeout
	press(KEY_L)
	await create_timer(0.3).timeout
	check(dialogue.journal, "Journal opens")
	press(KEY_ESCAPE)
	check(not paused and not dialogue.journal, "Esc dismisses journal first")
	press(KEY_ESCAPE)
	await create_timer(0.7).timeout
	check(paused, "Global pause from dialogue")
	press(KEY_ESCAPE)
	await create_timer(0.35).timeout
	check(not paused, "Resume dialogue")
	press(KEY_F)
	await create_timer(2.2).timeout
	check(dialogue.choosing and not dialogue.fast, "Fast forward stops on choices")
	press(KEY_R)
	await create_timer(4.0).timeout
	check(dialogue.choosing and dialogue.history.size() == 2, "Auto waits for player")
	var e := InputEventMouseButton.new()
	e.position = Vector2(1140,480)
	e.button_index = MOUSE_BUTTON_LEFT
	e.pressed = true
	root.push_input(e,true)
	check(dialogue.history.back().text.contains("чате"), "Choose second reply by pointer")
	await create_timer(4.2).timeout
	check(dialogue.ended, "Auto reaches the end")
	print("Dialogue: ", failures, " failures")
	quit(failures)
