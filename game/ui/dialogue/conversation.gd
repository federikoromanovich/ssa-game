extends Control

signal reply_selected(id: String)
signal finished

@export var speaker := "Сус"
@export_multiline var first_line := "Сфоткай меня на фоне моста,\nпока фонари горят."
@export_multiline var question := "Мама просила хоть одну фотку,\nгде я в форме и улыбаюсь."
@export var replies: Array[Dictionary] = [
	{"id":"smile", "answer":"А улыбаться ещё умеешь?",
	"reaction":"Вот сейчас смешно было.\nСнимай, пока не прошло."},
	{"id":"glasses", "answer":"Очки поправь.",
	"reaction":"Ты с мамой в одном чате, что ли?"},
	{"id":"together", "answer":"Давай лучше вместе.",
	"reaction":"Давай. Она всё равно первым делом\nспросит, как ты там."},
]

var history: Array[Dictionary] = []
var choosing := false
var ended := false
var journal := false
var automatic := false
var fast := false
var selected := 0
var elapsed := 0.0
var line_time := 0.0
var choice_time := 0.0
var line := ""
var reduced := false
var view

func _ready() -> void:
	restart()

func restart() -> void:
	elapsed = 0.0
	choosing = false
	ended = false
	journal = false
	automatic = false
	fast = false
	selected = 0
	history.clear()
	_say(first_line)

func _say(phrase: String) -> void:
	line_time = 0.0
	line = phrase
	history.append({"speaker":speaker, "text":phrase})

func advance() -> void:
	if journal:
		journal = false
	elif ended:
		restart()
	elif elapsed < 1.05:
		elapsed = 1.06
	elif choosing:
		var reply := replies[selected]
		choosing = false
		history.append({"speaker":"Ты", "text":reply.answer})
		_say(reply.reaction)
		reply_selected.emit(reply.id)
	elif history.size() == 1:
		_say(question)
	elif history.size() == 2 and not replies.is_empty():
		choosing = true
		choice_time = 0
		fast = false
	else:
		ended = true
		fast = false
		automatic = false
		finished.emit()

func _process(delta: float) -> void:
	if journal:
		return
	reduced = get_node("/root/PauseMenu").state.reduced_motion
	elapsed += delta
	if reduced:
		elapsed = maxf(elapsed, 1.1)
	if choosing:
		choice_time += delta
	elif not ended and elapsed >= 0.96:
		line_time += delta
		var duration := 0.8 if fast else maxf(2.6, 1.1 + line.length()*0.055)
		if (automatic or fast) and line_time >= duration:
			advance()

func _command(index: int) -> void:
	match index:
		0:
			if not choosing and not ended:
				fast = not fast
				automatic = false
		1:
			if not ended:
				automatic = not automatic
				fast = false
		2:
			journal = not journal

func _pointer(point: Vector2, click: bool) -> void:
	if is_instance_valid(view):
		var command: int = view.command_at(point)
		if command >= 0:
			if click:
				_command(command)
			return
		if choosing:
			var row: int = view.option_at(point)
			if row >= 0:
				selected = row
				if click:
					advance()
			return
	if click:
		advance()

func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	var key := KEY_NONE
	if event is InputEventKey and event.pressed and not event.echo:
		key = event.physical_keycode if event.physical_keycode else event.keycode
	if journal:
		if event.is_action_pressed("ui_cancel") or event.is_action_pressed("ui_accept") or key in [KEY_L, KEY_TAB]:
			journal = false
		elif (event is InputEventMouseButton or event is InputEventScreenTouch) and event.pressed:
			journal = false
	elif key in [KEY_L,KEY_TAB]:
		_command(2)
	elif key == KEY_F:
		_command(0)
	elif key == KEY_R:
		_command(1)
	elif choosing and (event.is_action_pressed("ui_down") or event.is_action_pressed("ui_up")):
		selected = posmod(selected + (1 if event.is_action_pressed("ui_down") else -1),replies.size())
	elif choosing and key >= KEY_1 and key < KEY_1 + replies.size():
		selected = key - KEY_1
		advance()
	elif event.is_action_pressed("ui_accept"):
		advance()
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		_pointer(event.position,true)
	elif event is InputEventScreenTouch and event.pressed:
		_pointer(event.position,true)
	elif event is InputEventMouseMotion and event.relative.length_squared() > 0.1:
		_pointer(event.position,false)
	else:
		# Esc passes through to the existing global pause layer.
		return
	get_viewport().set_input_as_handled()
