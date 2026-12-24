extends RefCounted

# Marks share a 48 × 48 grid. Origin is the centre of each mark.
static func draw(c: Control, index: int, ink: Color) -> void:
	match index:
		0:
			c.draw_arc(Vector2(0,-12),9,PI,TAU,16,ink,4,true)
			stroke(c, [-17,17,-17,-8,-11,-14,11,-14,17,-8,17,17,-17,17,-17,13], ink)
			stroke(c, [-10,13,-10,3,10,3,10,13], ink,3)
			c.draw_line(Vector2(-5,-6),Vector2(5,-6),ink,4)
		1:
			c.shape([-19,4, 3,-21, 17,-21, 5,-5, 19,-5, -12,24, -4,4], ink)
		2:
			for n in 8:
				var spoke := Vector2.from_angle(n*PI/4)
				c.draw_line(spoke*13,spoke*21,ink,8,true)
			c.draw_arc(Vector2.ZERO,12,0,TAU,32,ink,7,true)
			c.draw_circle(Vector2.ZERO,4,ink)
		3:
			c.draw_line(Vector2(-15,-21),Vector2(-15,21),ink,5,true)
			c.shape([-14,-18, 1,-18, 4,-14, 21,-14, 14,-5, 21,3, 1,3, -2,-1, -14,-1],ink)
		4:
			for y in [-16, -2]:
				c.shape([-21,y, 0,y+10, 21,y, 21,y+9, 0,y+20, -21,y+9],ink)

static func stroke(c: Control, points: Array, color: Color, width := 4) -> void:
	var path := PackedVector2Array()
	for n in range(0,points.size(),2):
		path.append(Vector2(points[n],points[n+1]))
	c.draw_polyline(path,color,width,true)
