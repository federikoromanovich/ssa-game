extends "res://ui/pause/ink.gd"

const OPEN := preload("sus.png")
const REST := preload("rest.png")
const BLACK := Color("060507")
const ACCENT := Color("ff161c")
const INTERIOR := Color(0.008,0.008,0.009,0.91)
const COMMANDS := ["F","R","L"]
const TIP := Vector2(398,760)
const PANEL := [Vector2(390,751),Vector2(438,774),Vector2(448,739),Vector2(494,771),
	Vector2(504,711),Vector2(1260,665),Vector2(1291,930),Vector2(547,842),
	Vector2(523,861),Vector2(470,810),Vector2(451,827)]
var talk
var display := weight(900,-1)
var caption := weight(715,0)

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	talk = get_parent()
	talk.view = self

func _process(_delta: float) -> void:
	queue_redraw()

func _draw() -> void:
	if talk.journal:
		_history()
		return
	if talk.elapsed < 0.87 and talk.elapsed > 0.23:
		_attention()
	if not talk.ended:
		if talk.elapsed >= 0.67:
			_portrait()
		if talk.elapsed >= 0.83:
			_bubble()
		if talk.choosing:
			_options()
	else:
		_repeat_badge()
	_commands()

func _attention() -> void:
	var p := smoothstep(0.23,0.34,talk.elapsed)
	var z := p * (1.0 - smoothstep(0.74,0.87,talk.elapsed))
	slant(Vector2(962,213),0.38,UNIT*z,0)
	shape([-15,-105, 19,-106, 9,-41, -7,-38],BLACK)
	shape([-9,-99, 11,-101, 4,-48, -3,-45],WHITE)
	shape([0,-38, 11,-25, 1,-12, -11,-23],BLACK)
	shape([0,-32, 6,-25, 1,-19, -6,-24],WHITE)
	reset()

func _portrait() -> void:
	var arrival := smoothstep(0.67,0.79,talk.elapsed)
	var speech: float = talk.line_time
	var end := minf(3.35,talk.line.length()*0.06)
	var speaking: bool = not talk.choosing and speech > 0.055 and speech < end
	var phase := fposmod(talk.elapsed+0.38,3.8)
	var blink: bool = not talk.reduced and phase < 0.122
	# Held cels at syllable boundaries, independent of the blink cycle.
	var mouth: bool = speaking and (talk.reduced or int(speech*11.0)%13 in [0,1,3,4,5,8,9,11])
	var tone := Color(WHITE,arrival)
	var p := Vector2(-86-121*(1-arrival),394+32*(1-arrival))
	draw_set_transform(p,0.0,UNIT*0.503)
	draw_texture(OPEN, Vector2.ZERO,tone)
	if not mouth:
		var lips := Rect2(614,610,204,137)
		draw_texture_rect_region(REST,lips,lips,tone)
	if blink:
		for eye: Rect2 in [Rect2(551,381,159,83),Rect2(797,393,89,79)]:
			draw_texture_rect_region(REST,eye,eye,tone)
	reset()

func _bubble() -> void:
	var reveal := smoothstep(0.83,0.968,talk.elapsed)
	var pop := 1.0 if talk.reduced else 1.0 + 0.04 * sin(reveal*PI)
	var scale_xy := Vector2(0.24+reveal*0.76,0.42+reveal*0.58)*pop
	draw_set_transform(TIP-TIP*scale_xy,0.0,scale_xy)
	var points := PackedVector2Array(PANEL)
	draw_colored_polygon(points,INTERIOR)
	points.append(points[0])
	draw_polyline(points,BLACK,22,true)
	draw_polyline(points,WHITE,10,true)
	reset()
	_plate(reveal)
	var fade := smoothstep(0.935,1.055,talk.elapsed)
	if fade > 0:
		var progress := 1.0 if talk.reduced or talk.choosing else smoothstep(0.0,0.105,talk.line_time)
		var y := 764.0 + 6*(1-progress)
		var words := Color(WHITE,fade*progress)
		var font_size := 31
		var lines: PackedStringArray = talk.line.split("\n")
		for row in lines:
			font_size = mini(font_size, int(31.0*656/maxf(1,measure(row,31,caption))))
		for row in lines:
			label(Vector2(562,y),row,font_size,words,caption)
			y += 39
		if talk.line_time > 0.52 and not talk.choosing:
			var bob := 0.0 if talk.reduced else 4*sin(talk.line_time*6.4)
			draw_set_transform(Vector2(1215,843+bob),-0.18)
			shape([-19,-12, 21,-13, 0,17],BLACK)
			shape([-15,-9, 15,-9, 0,11],WHITE)
			reset()

func _plate(t: float) -> void:
	draw_set_transform(Vector2(409,733),-0.253,Vector2(0.38+0.62*t,0.6+0.4*t))
	shape([-18,4, 66,-16, 54,-46, 303,-60, 328,8, 118,3, 125,24],BLACK)
	shape([3,3, 74,-11, 64,-39, 295,-52, 315,0, 110,-3, 115,14],WHITE)
	if t>0.79:
		var name_text: String = talk.speaker
		var pen := 187.0-measure(name_text,34,display)*0.5
		for i in name_text.length():
			var w := measure(name_text[i],34,display)
			if i==1:
				draw_rect(Rect2(pen-1,-44,w+2,43),BLACK)
			label(Vector2(pen,-13+i%2),name_text[i],34,WHITE if i==1 else BLACK,display)
			pen += w
	reset()

func _command_center(index: int) -> Vector2:
	return Vector2(1360+index*6,770+index*42)

func command_at(point: Vector2) -> int:
	for i in 3:
		if (talk.ended and i != 2) or (talk.choosing and i == 0):
			continue
		if Rect2(_command_center(i)-Vector2(20,21),Vector2(238,42)).has_point(point):
			return i
	return -1

func _commands() -> void:
	var labels := ["Быстро", "Авто " + ("вкл" if talk.automatic else "выкл"), "Журнал"]
	for i in 3:
		if (talk.ended and i != 2) or (talk.choosing and i == 0):
			continue
		var on: bool = (i == 0 and talk.fast) or (i == 1 and talk.automatic)
		slant(_command_center(i),[-0.06,0.012,-0.085][i],UNIT,0.08)
		var length := measure(labels[i],24,display)+57
		shape([-7,-22, 38,-18, length,-21, length-6,16, 32,18, 19,22, -9,15],BLACK)
		draw_rect(Rect2(1,-14,26,27),ACCENT if on else WHITE)
		label(Vector2(7,7),COMMANDS[i],19,WHITE if on else BLACK,display)
		label(Vector2(38,8),labels[i],24,ACCENT if on else WHITE,display)
		reset()

func _option_transform(i: int) -> Transform2D:
	var enter := 1.0 if talk.reduced else smoothstep(0,0.16,talk.choice_time-i*0.035)
	var at := Vector2(994+i*17+(1.0-enter)*670,403+i*88)
	if i == talk.selected:
		at.x -= 36
	return Transform2D(-0.085 + i*0.025, at)

func option_at(point: Vector2) -> int:
	for i in talk.replies.size():
		if Rect2(-31,-39,555,78).has_point(_option_transform(i).affine_inverse()*point):
			return i
	return -1

func _options() -> void:
	for i in talk.replies.size():
		draw_set_transform_matrix(_option_transform(i))
		var active: bool = i == talk.selected
		if active:
			shape([-96,36, 445,-53, 570,17, -34,49],ACCENT)
		shape([-32,-38, 543,-35, 510,34, -9,39],BLACK)
		shape([-21,-31, 531,-28, 502,27, -2,32],WHITE)
		if not active:
			shape([-14,-26, 521,-23, 497,21, 4,25],BLACK)
		if active:
			shape([-79,-21, 5,-3, -64,18],WHITE)
			shape([-67,-15, -12,-3, -59,11],BLACK)
		draw_circle(Vector2(33,0),17,BLACK if active else WHITE)
		label(Vector2(26,8),str(i+1),21,WHITE if active else BLACK,display)
		label(Vector2(65,9),talk.replies[i].answer,27,BLACK if active else WHITE,bold)
		reset()

func _repeat_badge() -> void:
	slant(Vector2(584,752),-0.086)
	shape([-39,-54, 528,-56, 466,19, -16,16],BLACK)
	shape([-64,25, 516,4, 486,21],ACCENT)
	label(Vector2(0,-5),"ENTER   Ещё раз",43,WHITE,display)
	reset()

func _history() -> void:
	draw_rect(Rect2(0,0,1600,900),Color(0,0,0,0.78))
	slant(Vector2(197,156),-0.073)
	shape([-36,-68, 531,-81, 438,11,-4,25],ACCENT)
	label(Vector2.ZERO,"ЖУРНАЛ",84,WHITE,heavy)
	reset()
	for i in talk.history.size():
		var entry: Dictionary = talk.history[i]
		var y: int = 258+i*143
		slant(Vector2(217,y),-0.06)
		shape([-20,-43,177,-42,152,8,-9,10],WHITE if entry.speaker == talk.speaker else ACCENT)
		label(Vector2(5,-5),entry.speaker,30,BLACK,display)
		reset()
		draw_multiline_string(caption,Vector2(435,y),entry.text,HORIZONTAL_ALIGNMENT_LEFT,959,32,3,WHITE)
		draw_line(Vector2(202,y+78),Vector2(1400,y+66),Color(1,1,1,0.32),2,true)
	label(Vector2(1150,838),"ESC   Вернуться",26,WHITE)
