extends "res://ui/pause/ink.gd"

func _ready() -> void:
	PauseMenu.state.seed_demo()
	PauseMenu.opened.connect(hide)
	PauseMenu.closed.connect(show)
	PauseMenu.closed.connect(queue_redraw)
	PauseMenu.restored.connect(queue_redraw)

func _draw() -> void:
	var state = PauseMenu.state
	slant(Vector2(50,96),-0.058)
	shape([-8,-46, 388,-46, 364,10, -8,10],INK)
	shape([-8,10, 368,10, -8,16],RED)
	label(Vector2(10,-5),"КАЗАРМА",42,WHITE,heavy)
	label(Vector2(251,-8),"ДЕНЬ",23,CYAN)
	reset()
	vitals(Vector2(63,773),state.hp,state.sp)
	var lines := [state.tracked_title(),state.partner_title()]
	for i in 2:
		if lines[i]:
			slant(Vector2(376,800+i*39))
			var text: String = ("ЦЕЛЬ   " if i == 0 else "В ПАРЕ   ") + lines[i]
			draw_rect(Rect2(-8,-27,measure(text,23)+19,35),INK)
			label(Vector2.ZERO,text,23,WHITE)
			reset()
	slant(Vector2(1087,835),-0.045)
	shape([0,-44,466,-44,449,13,0,13],INK)
	draw_rect(Rect2(15,-32,88,34),WHITE)
	label(Vector2(23,-7),"WASD",20,INK)
	label(Vector2(116,-7),"Идти",23,WHITE)
	draw_rect(Rect2(236,-32,68,34),CYAN)
	label(Vector2(248,-7),"ESC",20,INK)
	label(Vector2(317,-7),"Меню",23,WHITE)
