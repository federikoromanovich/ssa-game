extends CanvasLayer

signal restored
signal opened
signal closed
signal changed(section: int, index: int)

var art := preload("menu_art.gd").new()
var portrait := preload("portrait.gd").new()
var water := ColorRect.new()
var splash := ColorRect.new()
var music := AudioStreamPlayer.new()
var state := preload("menu_state.gd").new()
var enabled := true
var section := 0
var cursor := 0
var inside := false
var previous_mouse_mode: Input.MouseMode
var previous_focus: WeakRef
var leaving := false
var time := 0.0
var detail := 0.0
var selection_age := 0.0
var notice := ""
var notice_time := 0.0

func _ready() -> void:
	layer = 100
	process_mode = Node.PROCESS_MODE_ALWAYS
	add_to_group("persist")
	hide()
	set_process(false)

	_layer(water, preload("water.gdshader"))
	portrait.material = ShaderMaterial.new()
	portrait.material.shader = preload("cut.gdshader")
	add_child(portrait)
	art.menu = self
	add_child(art)
	_layer(splash, preload("splash.gdshader"))
	music.name = "MenuMusic"
	add_child(music)
	for extension in ["mp3", "ogg", "wav"]:
		var path: String = "res://ui/pause/meduza." + extension
		if ResourceLoader.exists(path, "AudioStream"):
			music.stream = load(path)
			break
	music.finished.connect(_repeat_music)

func _repeat_music() -> void:
	if visible and not leaving:
		music.play()

func _layer(rect: ColorRect, effect: Shader) -> void:
	rect.size = Vector2(1600,900)
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rect.material = ShaderMaterial.new()
	rect.material.shader = effect
	add_child(rect)

func _animate() -> void:
	var clock := 0.0 if state.reduced_motion else time
	water.material.set_shader_parameter("clock", clock)
	water.material.set_shader_parameter("amount",smoothstep(0.0,0.24,time))
	splash.visible = time < 0.46
	if splash.visible:
		splash.material.set_shader_parameter("phase",time/0.46)
	portrait.clock = clock
	portrait.particles = state.particles
	portrait.reveal = 1.0-pow(1.0-smoothstep(0.085,0.61,time),1.65)
	portrait.modulate.a = smoothstep(0.075,0.2,time)
	portrait.detail = smoothstep(0.0,1.0,detail)
	portrait.queue_redraw()
	art.modulate.a = smoothstep(0.16,0.40,time)
	art.queue_redraw()

func open() -> void:
	if visible or not enabled or get_tree().paused:
		return
	previous_mouse_mode = Input.mouse_mode
	var focus := get_viewport().gui_get_focus_owner()
	if focus:
		previous_focus = weakref(focus)
		focus.release_focus()
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	get_tree().paused = true
	inside = false
	leaving = false
	section = 0
	time = 0.0
	detail = 0.0
	selection_age = 0.0
	notice_time = 0.0
	_animate()
	show()
	if music.stream:
		music.volume_linear = 0.0
		music.play()
	set_process(true)
	opened.emit()

func close() -> void:
	if not visible:
		return
	leaving = true
	time = minf(time, 0.62)

func _finish() -> void:
	music.stop()
	hide()
	set_process(false)
	get_tree().paused = false
	Input.mouse_mode = previous_mouse_mode
	if previous_focus and previous_focus.get_ref() and previous_focus.get_ref().is_visible_in_tree():
		previous_focus.get_ref().grab_focus()
	previous_focus = null
	closed.emit()

func _process(delta: float) -> void:
	if music.playing:
		var target := 0.0 if leaving else 0.5
		music.volume_linear = move_toward(music.volume_linear, target, delta * (3.0 if leaving else 1.5))
	if leaving:
		time -= delta * 3.2
		if time <= 0.0 or state.reduced_motion:
			_finish()
			return
	else:
		time += delta
	if state.reduced_motion:
		time = maxf(time, 0.7)
	selection_age += delta
	notice_time -= delta
	detail = move_toward(detail, float(inside), 1.0 if state.reduced_motion else delta * 3.4)
	_animate()

func _back() -> void:
	if inside:
		inside = false
		notice_time = 0
		selection_age = 0
	else:
		close()

func _input(event: InputEvent) -> void:
	if not visible:
		if enabled and not get_tree().paused and event.is_action_pressed("ui_cancel"):
			get_viewport().set_input_as_handled()
			open()
		return
	get_viewport().set_input_as_handled()
	if leaving:
		return
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("ui_text_backspace"):
		_back()
	elif event.is_action_pressed("ui_up", true) or event.is_action_pressed("ui_focus_prev", true):
		_step(-1)
	elif event.is_action_pressed("ui_down", true) or event.is_action_pressed("ui_focus_next", true):
		_step(1)
	elif event.is_action_pressed("ui_accept"):
		_accept()
	elif event.is_action_pressed("ui_left") or event.is_action_pressed("ui_right"):
		if inside:
			section = posmod(section + (1 if event.is_action_pressed("ui_right") else -1), 5)
			cursor = 0
			_reset_selection()
		else:
			_step(1 if event.is_action_pressed("ui_right") else -1)
	elif event is InputEventMouseButton and event.pressed:
		match event.button_index:
			MOUSE_BUTTON_RIGHT: _back()
			MOUSE_BUTTON_WHEEL_UP: _step(-1)
			MOUSE_BUTTON_WHEEL_DOWN: _step(1)
			MOUSE_BUTTON_LEFT: _point(event.position, true)
	elif event is InputEventMouseMotion and time >= 0.6 and event.relative.length_squared() > 0.1:
		_point(event.position, false)
	elif event is InputEventScreenTouch and event.pressed:
		_point(event.position, true)

func _point(pos: Vector2, click: bool) -> void:
	if not is_instance_valid(art) or detail != float(inside):
		return
	var hit: int = art.hit_test(pos)
	if hit == -2 and click:
		_back()
	elif hit == -3 and click:
		_accept()
	elif hit >= 0:
		if (cursor if inside else section) != hit:
			_select(hit)
		if click:
			_accept()

func _step(direction: int) -> void:
	var count := state.rows(section).size() if inside else 5
	if count:
		_select(posmod((cursor if inside else section) + direction, count))

func _select(index: int) -> void:
	if inside:
		cursor = index
	else:
		section = index
	_reset_selection()

func _reset_selection() -> void:
	selection_age = 0
	notice_time = 0

func _accept() -> void:
	if not inside:
		cursor = 0
		inside = true
		_reset_selection()
	elif detail >= 1.0 and cursor < state.rows(section).size():
		notice = state.activate(section, cursor)
		notice_time = 1.65
		changed.emit(section, cursor)

func save_to_state(data: Dictionary) -> void:
	data["field_menu"] = state.snapshot()

func load_from_state(data: Dictionary) -> void:
	state.restore(data.field_menu if data.get("field_menu") is Dictionary else {})
	cursor = 0
	notice_time = 0
	restored.emit()
