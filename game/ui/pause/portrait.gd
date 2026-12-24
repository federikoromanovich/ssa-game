extends "ink.gd"

const SUS := preload("sus.png")
var clock := 0.0
var reveal := 0.0
var detail := 0.0
var particles := true

func _draw() -> void:
	var slide := 1.0 - reveal
	var t := clock
	var origin := Vector2(-slide * 410.0, 0)
	draw_set_transform(origin)
	shape([-550,0, 629,0, 209,900, -550,900], WHITE)
	shape([0,86, 280,139, 232,160, 0,152], INK)
	shape([0,765, 252,832, 185,909, 0,869], INK)
	slant(origin+Vector2(12,134), -PI/2, Vector2(1.09,1.33), -0.10)
	label(Vector2(-790,161),"С.С.А",270,INK,heavy)
	reset()
	# The portrait follows the splash, settling just below the lower edge.
	var pivot := Vector2(261 + sin(t*1.35)*11, 983 + sin(t*1.85)*13 - 970*slide)
	var tilt := 0.225 - detail*0.36 + 0.025*sin(t*1.42) - 0.16*slide
	pivot += Vector2(-52,95)*detail
	var ratio := 0.773 + detail*0.216
	var anchor := Transform2D(PI+tilt, UNIT*ratio, 0, pivot)
	anchor = anchor.translated_local(Vector2(-572,0))
	draw_set_transform_matrix(anchor.translated(Vector2(7,4)))
	draw_texture(SUS, Vector2.ZERO, Color(0.0,0.65,1.0,0.7))
	draw_set_transform_matrix(anchor)
	draw_texture(SUS, Vector2.ZERO)
	# Specular glints on both irises follow the moving water.
	for eye in [Vector2(540,305),Vector2(790,300)]:
		var lum := pow(maxf(0.0,cos(t*3.2 + eye.x*0.002)),8.0)
		var glint: Vector2 = eye+Vector2(sin(t*3.2)*6,0)
		draw_line(glint-Vector2(19,0)*lum,glint+Vector2(19,0)*lum,Color(WHITE,lum),2.6,true)
		draw_line(glint-Vector2(0,14)*lum,glint+Vector2(0,14)*lum,Color(WHITE,lum),2.6,true)
	reset()
	_tags(anchor, t)
	if particles:
		_drift(t)
		if t < 0.8:
			_foam(t)

func _tags(frame: Transform2D, t: float) -> void:
	# Two strands of a ball chain trail independently in the water.
	var end := frame * Vector2(600 + 68*sin(t*2.7),1022 + 25*cos(t*2.8))
	for side in [-1,1]:
		var start := frame * Vector2(570+side*195,1230)
		var prev := start
		for i in range(1,37):
			var u := i/36.0
			var bend := sin(u*PI)
			var pos := start.lerp(end,u) + Vector2(46*sin(2.6*t-u*3)+side*19, -36+side*20)*bend
			draw_line(prev,pos,INK,3,true)
			draw_circle(pos,3.8,INK,true,-1,true)
			draw_circle(pos-Vector2(1,1),1.25,WHITE)
			prev = pos
	for n in 2:
		draw_set_transform(end,0.55*sin(t*2.75+n*0.37)-0.58+n*0.47,UNIT)
		var points := [-9,-6,9,-6,20,6,20,54,10,64,-10,64,-20,54,-20,6]
		shape(points,INK)
		if n:
			shape([-8,-2,8,-2,16,6,16,52,8,60,-8,60,-16,52,-16,6],CYAN)
			draw_circle(Vector2(0,6),4,INK)
			for y in [16,22,29,44,48,53]:
				draw_line(Vector2(-11,y),Vector2(11,y),INK,2)
			draw_rect(Rect2(-10,33,12,7),INK)
	reset()

func _drift(t: float) -> void:
	for i in 53:
		var cycle := fposmod(i*0.618+t*(0.035+i%6*0.008),1.0)
		var x := fposmod(i*573.13,1580.0)+sin(t+i)*21
		var point := Vector2(x,930.0-cycle*1000)
		var r := 2.0+fposmod(i*7.7,6)
		if i % 4:
			draw_circle(point,r*0.46,Color(0.65,1,1,0.32))
			if i % 5 == 0:
				draw_arc(point,r*1.6,1.1,5.7,17,Color(0.68,1,1,0.42),2,true)
		else:
			draw_set_transform(point, sin(i+t)*1.3,UNIT*r)
			shape([0,-2,0.58,0,0,2,-0.58,0],Color(1,0.18,0.48,0.46) if i%3 else Color(0,0.85,1,0.65))
			reset()

func _foam(t: float) -> void:
	# Bubbles break off the central jet and accelerate towards the surface.
	for i in 106:
		var age := (t-0.085-fposmod(i*0.0331,0.24)) / 0.46
		if age <= 0 or age >= 1:
			continue
		var side := 1.0 if i%2 else -1.0
		var x := 806.0 + side * (fposmod(i*37.69,309.0)+age*392)
		var y := 974.0 - fposmod(i*131.54,780.0) - 990*age*age
		var at := Vector2(x+sin(i+age*7)*27,y)
		var r := (7.0 + fposmod(i*8.46,22)) * sin(age*PI)
		draw_set_transform(at,side*0.4,Vector2(1,1.05+age*0.4))
		draw_circle(Vector2.ZERO,r,Color(0.13,0.8,1,0.33),true,-1,true)
		draw_arc(Vector2.ZERO,r,0.06,5.72,24,Color(0.46,0.94,1,0.79),maxf(0.3,r*0.22),true)
		draw_arc(Vector2.ZERO,r*0.70,3.54,4.76,12,WHITE,maxf(0.3,r*0.19),true)
		draw_circle(Vector2(r*0.33,r*0.5),r*0.15,CYAN)
	reset()
