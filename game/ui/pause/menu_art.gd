extends "ink.gd"

const Icons := preload("icons.gd")
const NAMES := ["ПРЕДМЕТЫ", "СПОСОБНОСТИ", "НАСТРОЙКИ", "КВЕСТЫ", "БРАТЬЯ"]
const HINTS := ["Использовать предмет", "Применить способность", "Изменить настройки", "Выбрать цель", "Выбрать напарника"]
const EMPTY := ["Рюкзак пуст", "Способностей пока нет", "", "Нет активных квестов", "Отряд пока пуст"]
const POSITIONS := [Vector2(824,354),Vector2(746,442),Vector2(722,522),Vector2(736,604),Vector2(763,683)]
const ANGLES := [-0.31,-0.204,-0.115,-0.012,0.077]
const SIZES := [475.0,585.0,509.0,344.0,320.0]
var menu
var hits := []
var slash := Polygon2D.new()

func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	slash.material = CanvasItemMaterial.new()
	slash.material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	slash.color = Color("ff1220")
	add_child(slash)

func hit_test(point: Vector2) -> int:
	for hit in hits:
		if hit.rect.has_point(hit.frame.affine_inverse() * point):
			return hit.index
	return -1

func target(frame: Transform2D, rect: Rect2, index: int, priority := false) -> void:
	var hit := {"frame":frame, "rect":rect, "index":index}
	if priority:
		hits.push_front(hit)
	else:
		hits.append(hit)

func _draw() -> void:
	hits.clear()
	slash.hide()
	var t: float = menu.time
	var d := smoothstep(0.0,1.0,menu.detail)
	var motion: bool = not menu.state.reduced_motion
	var kick := pow(1.0 - clampf(menu.selection_age*6,0,1),3.0) if motion else 0.0
	if d < 0.83:
		for i in 5:
			if i != menu.section:
				_entry(i,t,d,kick,false)
		_entry(menu.section,t,d,kick,true)
	if d > 0.05:
		_panel(d,kick)
	vitals(Vector2(69,48),menu.state.hp,menu.state.sp)
	_footer()

func _entry(i: int, t: float, d: float, kick: float, selected: bool) -> void:
	var appear := smoothstep(0.13+i*0.024,0.49+i*0.024,t)
	if appear <= 0.0:
		return
	var angle: float = ANGLES[i]
	var pos: Vector2 = POSITIONS[i]
	var zoom := 1.0 + d * 1.1
	pos += Vector2((1.0-appear)*125, (1.0-appear)*200)
	pos = Vector2(800,450)+(pos-Vector2(800,450))*zoom
	var w: float = SIZES[i]
	var alpha := appear * (1.0-smoothstep(0.0,0.56,d))
	if selected:
		pos.x += 24.0 - 39.0*kick
		w *= 1.095
	var frame := slant(pos,angle,UNIT*zoom,0.24)
	var base := Color("58f5ff") if i%2 == 0 else Color("35dbff")
	var ink := Color(Color.BLACK if selected else base,alpha)
	target(frame,Rect2(-74,-74,w+93,83),i,selected)
	if selected:
		var tip := w+57+kick*88
		shape([-116,-3, tip,-95, w+15,6], Color(1,0.17,0.51,alpha))
		shape([-129,-6, tip-6,-101, w+11,1],Color(WHITE,alpha))
		slash.polygon = frame * PackedVector2Array([Vector2(-126,-6),Vector2(tip-7,-101),Vector2(w+14,4)])
		slash.modulate.a = alpha
		slash.show()
	draw_set_transform_matrix(frame.translated_local(Vector2(-40,-34)))
	Icons.draw(self,i,Color(WHITE,alpha) if selected else ink)
	var px := 104 if selected else 90
	var stretch := w / measure(NAMES[i],px,heavy)
	draw_set_transform_matrix(frame.scaled_local(Vector2(stretch,1)))
	if not selected:
		label(Vector2(1,4),NAMES[i],px,Color(0,0.04,0.39,alpha*0.60),heavy)
	label(Vector2.ZERO,NAMES[i],px,ink,heavy)
	reset()

func _panel(d: float,kick: float) -> void:
	var section: int = menu.section
	var cursor: int = menu.cursor
	var rows: Array = menu.state.rows(section)
	var x := 675.0 + 1010.0*pow(1.0-d,2.4)
	var header := slant(Vector2(x,201),-0.085,UNIT,0.19)
	shape([-55,-76, 860,-90, 778,12,-33,12], INK)
	shape([-59,16, 822,-16, 748,16],RED)
	draw_set_transform_matrix(header.translated_local(Vector2(31,-35)).scaled_local(UNIT*1.25))
	Icons.draw(self,section,WHITE)
	draw_set_transform_matrix(header.translated_local(Vector2(79,0)).scaled_local(Vector2(minf(1,723.0/measure(NAMES[section],87,heavy)),1)))
	label(Vector2.ZERO,NAMES[section],87,WHITE,heavy)
	reset()
	if rows.is_empty():
		label(Vector2(x,380),EMPTY[section],38,WHITE)
		return
	cursor = clampi(cursor,0,rows.size()-1)
	var first := clampi(cursor-2,0,maxi(0,rows.size()-5))
	for i in range(first,mini(rows.size(),first+5)):
		var active := cursor == i
		var p := Vector2(x-8*(i-first)+(20-24*kick if active else 0),260+(i-first)*73)
		var frame := slant(p,-0.046,UNIT,0.16)
		shape([0,0, 814,0, 786,67, 0,67], WHITE if active else Color("020937"))
		target(frame,Rect2(0,0,797,70),i)
		if active:
			shape([-33,9, 21,32, -40,59],RED)
		label(Vector2(33,46),rows[i].title,35,INK if active else WHITE,bold,532)
		var value: String = rows[i].value
		label(Vector2(754-measure(value,28),44),value,28,BLUE if active else CYAN)
	reset()
	var y := 286 + mini(5,rows.size())*73
	var desc := Vector2(x-20,y)
	var item: Dictionary = rows[cursor]
	draw_multiline_string(body,desc,item.description,HORIZONTAL_ALIGNMENT_LEFT,812,27,3,WHITE)
	var action := slant(desc+Vector2(-8,100))
	shape([0,-39, 340,-39, 315,12, 0,12],CYAN)
	target(action,Rect2(0,-39,320,51),-3)
	label(Vector2(17, -4),item.action.to_upper(),24,INK)
	if menu.notice_time > 0:
		label(Vector2(365,-4),menu.notice,26,WHITE)
	reset()
	if rows.size()>5:
		label(Vector2(1448,220),"%d / %d" % [cursor+1,rows.size()],21,WHITE)

func _footer() -> void:
	var hint: String = "←  →   Сменить раздел" if menu.inside else HINTS[menu.section]
	var end := 1542
	var frame := slant(Vector2(end,798))
	label(Vector2(-measure(hint,30),0),hint,30,WHITE)
	draw_line(Vector2(-431,10),Vector2(72,10),CYAN,2,true)
	reset()
	var confirm := "Выбор" if menu.inside else "Открыть"
	var back := "Назад" if menu.inside else "Закрыть"
	var pos := end
	for sign_text in [["ESC",back,-2],["ENTER",confirm,-3]]:
		var width := measure(sign_text[1],23)
		var cap := measure(sign_text[0],18)+21.0
		pos -= int(width+cap+15)
		frame = slant(Vector2(pos,850))
		draw_rect(Rect2(0,-24,cap,32),WHITE)
		label(Vector2(10,-2),sign_text[0],18,INK)
		label(Vector2(cap+12,0),sign_text[1],23,WHITE)
		target(frame,Rect2(-10,-32,width+cap+27,52),sign_text[2])
		reset()
		pos -= 26
