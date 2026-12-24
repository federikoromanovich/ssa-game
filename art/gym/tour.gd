extends SceneTree
## Silent walkthrough of the same hall used in walk.tscn at 60 fps.
const ROLL_IN := 20
const SHOTS := [
	[210, Vector3(-2.72,1.655,4.24), Vector3(-1.01,1.68,2.52),
		Vector3(.02,1.36,-2.62), Vector3(.35,1.87,-3.72), 62.0],
	[114, Vector3(-2.48,1.03,1.48), Vector3(-2.66,.86,.54),
		Vector3(-3.48,.61,.8), Vector3(-3.48,.61,.62), 45.0],
	[126, Vector3(1.34,.66,-2.09), Vector3(1.95,1.13,-2.18),
		Vector3(3.21,.43,-3.52), Vector3(3.23,.56,-3.58), 50.0],
	[138, Vector3(-1.4,2.1,-2.64), Vector3(-.2,2.81,-2.91),
		Vector3(-.13,3.10,-4.42), Vector3(0,3.37,-4.46), 54.0],
	[168, Vector3(-2.62,1.54,-3.75), Vector3(-1.24,2.13,-3.69),
		Vector3(1.5,2.23,1.79), Vector3(.02,1.64,2.5), 67.0],
	[204, Vector3(2.94,3.47,4.21), Vector3(2.53,1.72,3.28),
		Vector3(-.41,1.26,-.81), Vector3(-.72,1.82,-1.47), 66.0],
]
var destination: String
var view := Camera3D.new()
var film := SubViewport.new()


func _initialize():
	destination = OS.get_cmdline_user_args()[0]
	start.call_deferred()


func start():
	film.size = Vector2i(1280,720)
	film.msaa_3d = Viewport.MSAA_4X
	film.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(film)
	film.add_child(load("res://locations/gym/hall.tscn").instantiate())
	film.add_child(view)
	view.make_current()
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_MINIMIZED)
	var count := 0
	for segment in SHOTS:
		count += segment[0]
	# Explicit draws keep the subviewport rendering if the window is covered.
	for i in range(-ROLL_IN, count):
		pose(maxi(i,0))
		if i < 0 or i % 12 == 0:
			await process_frame
		view.force_update_transform()
		RenderingServer.force_draw(false, 1.0/60)
		if i >= 0:
			var file := destination.path_join("%04d.png" % i)
			if film.get_texture().get_image().save_png(file) != OK:
				printerr("Capture failed: ", file)
				quit(1)
				return
			if i % 120 == 0:
				print("Frame ", i)
	print("Frames saved: ", count)
	quit()


func pose(i: int):
	for segment in SHOTS:
		if i >= segment[0]:
			i -= segment[0]
			continue
		var t := float(i) / float(segment[0] - 1)
		t = lerpf(t, smoothstep(0.0,1.0,t), .62)
		view.position = segment[1].lerp(segment[2],t)
		view.look_at(segment[3].lerp(segment[4],t))
		view.fov = segment[5]
		return
