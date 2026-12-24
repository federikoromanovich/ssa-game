extends "res://ui/pause/ink.gd"

const BLACK := Color("040305")
const SCARLET := Color("ff2115")
const STAMP := Color("0d0e12")
const UPPER := [Vector2(0,115),Vector2(264,69),Vector2(585,43),Vector2(670,55),
	Vector2(1060,36),Vector2(1377,74),Vector2(1600,94)]
const LOWER := [Vector2(0,831),Vector2(210,850),Vector2(491,834),Vector2(892,864),
	Vector2(1200,851),Vector2(1600,783)]

@export_range(1,12) var month := 5:
	set(value):
		month = value
		queue_redraw()
@export_range(1,31) var day := 8:
	set(value):
		day = value
		queue_redraw()
@export var weekday := "ВОСКРЕСЕНЬЕ":
	set(value):
		weekday = value
		queue_redraw()
@export var slot := "Вечер":
	set(value):
		slot = value
		queue_redraw()

var title_font := weight(925, -2)

func _draw() -> void:
	_band(UPPER, 0)
	_band(LOWER, 900)
	_date()
	_weather()
	_weekday()
	_time_slot()

func _band(edge: Array, border: float) -> void:
	var paper := PackedVector2Array(edge)
	paper.append(Vector2(1600, border))
	paper.append(Vector2(0, border))
	draw_colored_polygon(paper, BLACK)
	# Keep all nested stars inside the ink silhouette.
	for i in range(17):
		var x := 31 + 98*i
		var j := 1
		while edge[j].x < x:
			j += 1
		var a: Vector2 = edge[j-1]
		var b: Vector2 = edge[j]
		var limit := lerpf(a.y, b.y, (x-a.x)/(b.x-a.x))
		var radius := absf(border-limit) * 0.48
		var center := Vector2(x, border + (limit-border)*0.32)
		var rot := i*0.68 + border
		for k in 2:
			var star := PackedVector2Array()
			for n in 11:
				var ray := Vector2.from_angle(rot+n*PI/5)
				star.append(center+ray*radius*(0.5 if n%2 else 1.0))
			draw_polyline(star, STAMP, maxf(2, radius*0.11), true)
			radius *= 0.57

func _stroke(text: String, px: int, thickness: int, tint: Color) -> void:
	# Offset the whole word to preserve a continuous cut-paper edge under slant.
	for i in 16:
		label(Vector2.from_angle(i * TAU / 16) * thickness, text, px, tint, title_font)

func _stretch(text: String, px: int, width: float) -> float:
	return width / maxf(measure(text,px,title_font),1)

func _date() -> void:
	shape([44,118, 82,35, 175,47, 237,15, 283,120, 139,183, 118,152, 100,164],WHITE)
	shape([52,112, 88,42, 176,53, 223,26, 268,117, 146,163, 128,131, 98,154],BLACK)
	var m := str(month)
	slant(Vector2(71,108),0.05,Vector2(_stretch(m,89,61),1),0.19)
	_stroke(m,89,4,WHITE)
	label(Vector2.ZERO,m,89,BLACK,title_font)
	reset()
	shape([85,127, 188,56, 194,62, 99,135],WHITE)
	var d := str(day)
	slant(Vector2(149,130),-0.085,Vector2(_stretch(d,143,89),1),0.02)
	_stroke(d,143,14,WHITE)
	_stroke(d,143,7,BLACK)
	label(Vector2.ZERO,d,143,WHITE,title_font)
	reset()

func _weather() -> void:
	slant(Vector2(233,35),-0.34,UNIT,-0.01)
	shape([-1,-1,95,0,97,77,2,81],WHITE)
	draw_circle(Vector2(66,26),17,BLACK,true,-1,true)
	draw_circle(Vector2(74,21),16,WHITE,true,-1,true)
	draw_circle(Vector2(31,49),12,BLACK,true,-1,true)
	draw_circle(Vector2(46,45),17,BLACK,true,-1,true)
	draw_circle(Vector2(64,51),11,BLACK,true,-1,true)
	shape([15,61,24,49,66,50,78,61],BLACK)
	reset()

func _weekday() -> void:
	var text := weekday.to_upper()
	slant(Vector2(128,168),-0.238,UNIT,-0.05)
	shape([-9,10, -8,-43, 29,-47, 45,-43, 78,-49, 194,-45, 188,11, 86,8, 72,13],WHITE)
	slant(Vector2(128,168),-0.238,Vector2(_stretch(text,45,180),1),-0.05)
	_stroke(text,45,7,BLACK)
	_stroke(text,45,4,SCARLET)
	label(Vector2.ZERO,text,45,BLACK,title_font)
	reset()

func _time_slot() -> void:
	slant(Vector2(40,243),-0.37,Vector2(_stretch(slot,53,108),1),0.05)
	_stroke(slot,53,6,WHITE)
	label(Vector2.ZERO,slot,53,BLACK,title_font)
	reset()
