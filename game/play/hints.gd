extends "res://ui/pause/ink.gd"
## Keyboard legend and contextual action in the project's 1600 × 900 canvas.

const PLACES := ["Набережная", "Спортзал", "Вкусно и точка"]
const CONTROLS := [
	["WASD", "Ходьба"], ["Shift", "Бег"], ["E", "Действие"],
	["ЛКМ", "Поворот"], ["Колесо", "Масштаб"], ["F", "Лицо"], ["H", "Подсказки"]
]
const INTRO := 8.0
const TITLE := 3.2

var caption := "":
	set(value):
		if caption == value:
			return
		caption = value
		if not caption.is_empty():
			_action = caption
		_describe()
		set_process(true)

var _place := -1
var _action := ""
var _time := 0.0
var _help_until := 0.0
var _reveal := 0.0
var _legend := 0.0
var _display := weight(890, -1)

func _ready() -> void:
	size = Vector2(1600, 900)
	mouse_filter = MOUSE_FILTER_IGNORE
	set_process(false)

func arrive(index: int) -> void:
	_help_until = INTRO if _place < 0 else 0.
	_place = index
	_time = 0.
	caption = ""
	_action = ""
	_reveal = 0.
	_legend = 0.
	accessibility_name = PLACES[index]
	_describe()
	set_process(true)
	queue_redraw()

func toggle_help() -> void:
	_help_until = 0. if _time < _help_until else INF
	_describe()
	set_process(true)

func _describe() -> void:
	var words := PackedStringArray()
	if caption:
		words.append("E — " + caption)
	if _time < _help_until:
		for pair in CONTROLS:
			words.append(" — ".join(pair))
		for i in PLACES.size():
			words.append(str(i+1) + " — " + PLACES[i])
	accessibility_description = ". ".join(words)

func _process(delta: float) -> void:
	var old := _time
	_time += delta
	if old < _help_until and _time >= _help_until:
		_describe()
	var help_target := 1. if _time < _help_until else 0.
	var action_target := 0. if caption.is_empty() else 1.
	_legend = move_toward(_legend, help_target, 5.*delta)
	_reveal = move_toward(_reveal, action_target, 7.*delta)
	queue_redraw()
	if _time >= TITLE and (_time >= _help_until or is_inf(_help_until)) and _legend == help_target and _reveal == action_target:
		set_process(false)

func _draw() -> void:
	if _place < 0:
		return
	if _time < TITLE:
		var enter := 1.-pow(1.-clampf(_time/.35, 0., 1.), 3.)
		var leave := smoothstep(TITLE-.28, TITLE, _time)
		var title: String = PLACES[_place].to_upper()
		var width := measure(title, 35, _display)+98.
		slant(Vector2(32.-(1.-enter+leave)*(width+36.), 38.), -.022)
		shape([-5,5, width+6,5, width-6,64, -5,66], INK)
		shape([0,0, width,0, width-12,54, 0,58], WHITE)
		shape([0,0, 58,0, 48,57, 0,58], BLUE)
		shape([width-4,0, width+10,0, width-1,54, width-15,54], RED)
		label(Vector2(15,41), str(_place+1), 33, WHITE, _display)
		label(Vector2(69,41), title, 35, INK, _display)
		reset()
	if _legend > 0.:
		var shift := 112.*(1.-smoothstep(0.,1.,_legend))
		_row(Vector2(34,799+shift), [["1",PLACES[0]], ["2",PLACES[1]], ["3",PLACES[2]]])
		_row(Vector2(34,843+shift), CONTROLS)
	if _reveal > 0.:
		var width := measure(_action, 29)+105.
		slant(Vector2(1564.-width, 805.+108.*(1.-smoothstep(0.,1.,_reveal))), -.025)
		shape([-3,8, width+10,6, width,62, -3,70], CYAN)
		shape([0,0, width,0, width,60, 0,64], INK)
		shape([5,4, 66,4, 58,59, 5,60], WHITE)
		label(Vector2(20,46), "E", 39, INK, _display)
		label(Vector2(78,42), _action, 29, WHITE)
		reset()

func _row(at: Vector2, pairs: Array) -> void:
	var width := 0.
	for pair in pairs:
		width += measure(pair[0],21) + measure(pair[1],21,body) + 35.
	slant(at, 0., UNIT, .13)
	shape([0,-21, width+8,-21, width,19, 0,19], Color(INK,.91))
	var x := 14.
	for pair in pairs:
		label(Vector2(x,7),pair[0],21,CYAN)
		x += measure(pair[0],21)+9.
		label(Vector2(x,7),pair[1],21,WHITE,body)
		x += measure(pair[1],21,body)+26.
	reset()
