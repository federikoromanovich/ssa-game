extends SceneTree
## Capture the actual in-game solver at two physics steps per frame.
## Launch with --fixed-fps 30 --disable-render-loop --resolution 1280x720.
var destination: String
var world: Node3D
var actor: CharacterBody3D
var camera: Camera3D

func _initialize() -> void:
	run.call_deferred()

func key(code: Key, down: bool) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = code
	event.keycode = code
	event.pressed = down
	Input.parse_input_event(event)
	Input.flush_buffered_events()

func tap(code: Key) -> void:
	key(code,true)
	key(code,false)

func run() -> void:
	var args := OS.get_cmdline_user_args()
	destination = args[0]
	var preview := args.size()>1
	world = load("res://play/third_person.tscn").instantiate()
	root.add_child(world)
	actor = world.get_node("Player")
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_MINIMIZED)
	# Hide help in the reel. All movement and contacts still use live controls.
	for node in world.get_children():
		if node is CanvasLayer:
			node.hide()
	camera = Camera3D.new()
	camera.near = .025
	root.add_child(camera)
	camera.make_current()
	for i in range(-10,630):
		match i:
			80: key(KEY_W,true)
			132: key(KEY_SHIFT,true)
			157: key(KEY_SHIFT,false)
			169: key(KEY_W,false)
			185,305: tap(KEY_E)
			355:
				world.visit(1)
				actor.position = Vector3(-2.31,.005,-3.23)
			371,473: tap(KEY_E)
			585:
				world.visit(2)
				key(KEY_W,true)
		await process_frame
		var focus := actor.global_position
		var t := float(i)
		if i<80:
			var view := smoothstep(.0,85.,t)
			shot(focus+Vector3(.32-.55*view,1.68,-.77-.18*view),focus+Vector3(0,1.67,.0),40.)
		elif i<170:
			var a := smoothstep(82.,174.,t)*1.44
			shot(focus+Vector3(-3.1*sin(a),1.53-.44*sin(a),3.1*cos(a)),focus+Vector3.UP*1.03,48.)
		elif i<355:
			var a := smoothstep(169.,256.,t)
			var b := smoothstep(283.,345.,t)
			var distance := 3.64-1.10*(a-b)
			var angle := .13+.71*a+.86*b
			var pivot := focus+Vector3(.49*actor.motion.sit,1.-.145*actor.motion.sit,0)
			shot(pivot+Vector3(-cos(angle)*distance,.64,sin(angle)*distance),pivot,46.)
		elif i<585:
			var a := smoothstep(381.,487.,t)
			var pivot := Vector3(-2.,1.04,-4.24)
			var angle := 1.17-1.51*a+.71*smoothstep(481.,584.,t)
			var distance := 2.98-.95*sin(PI*a)
			shot(pivot+Vector3(distance*sin(angle),.45,distance*cos(angle)),pivot,47.)
		else:
			shot(focus+Vector3(1.,1.65,3.05),focus+Vector3.UP*1.08,49.)
		if preview and i>=0 and i not in [1,37,40,44,55,79,85,110,142,148,154,161,170,182,193,210,220,231,236,243,251,276,310,322,340,355,374,393,413,420,427,434,440,450,460,482,513,533,547,569,584,600,629]:
			continue
		RenderingServer.force_draw(false,1./30.)
		if i>=0:
			var path := destination.path_join("%04d.png"%i)
			if root.get_texture().get_image().save_png(path)!=OK:
				quit(1)
				return
			if i%30==0 or preview:
				print(i," stage ",actor.action.stage," ",actor.position," sit ",actor.motion.sit)
	key(KEY_W,false)
	quit()

func shot(eye: Vector3, subject: Vector3, fov: float) -> void:
	camera.global_position = eye
	camera.look_at(subject)
	camera.fov = fov
	camera.force_update_transform()
