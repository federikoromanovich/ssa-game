extends Control

const TYPE := preload("fonts/Montserrat.ttf")
const INK := Color("02061c")
const BLUE := Color("00209c")
const CYAN := Color("64f9ff")
const RED := Color("ff1438")
const WHITE := Color.WHITE
const UNIT := Vector2.ONE
var heavy := weight(925, -4)
var bold := weight(750)
var body := weight(560)

func weight(value: int, spacing := 0) -> FontVariation:
	var font := FontVariation.new()
	font.base_font = TYPE
	font.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): value}
	font.spacing_glyph = spacing
	return font

func shape(coords: Array, color: Color) -> void:
	var points := PackedVector2Array()
	for i in range(0, coords.size(), 2):
		points.append(Vector2(coords[i], coords[i+1]))
	draw_colored_polygon(points, color)

func label(at: Vector2, text: String, px: int, color: Color, font: Font = bold, max_width := -1.0) -> void:
	draw_string(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, max_width, px, color)

func measure(text: String, px: int, font: Font = bold) -> float:
	return font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x

func slant(at: Vector2, angle := 0.0, stretch := UNIT, lean := 0.16) -> Transform2D:
	var transform := Transform2D(Vector2(stretch.x, 0), Vector2(-lean, 1) * stretch.y, Vector2.ZERO)
	transform = transform.rotated(angle)
	transform.origin = at
	draw_set_transform_matrix(transform)
	return transform

func reset() -> void:
	draw_set_transform_matrix(Transform2D.IDENTITY)

func vitals(at: Vector2, hp: int, sp: int) -> void:
	slant(at, 0, UNIT, 0.12)
	shape([-8,6, 259,6, 250,85, -8,85], INK)
	shape([0,0, 259,0, 259,78, 0,78], WHITE)
	for i in 2:
		var value := hp if i == 0 else sp
		var y := 30 + i * 32
		label(Vector2(15,y), "HP" if i == 0 else "SP", 20, INK)
		label(Vector2(98-measure(str(value),24),y), str(value), 24, INK)
		draw_rect(Rect2(108,y-14,135,12),Color("ccd9eb"))
		draw_rect(Rect2(108,y-14,value*1.35,12),RED if i == 0 else Color("009fe9"))
	reset()
