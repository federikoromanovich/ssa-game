extends SceneTree
## 30 frames per second. Each shot starts and ends in the guest area.
const ROLL_IN := 12
const SHOTS := [
	[96, Vector3(-3.80,1.51,5.69), Vector3(-3.34,1.56,3.89),
		Vector3(-1.29,1.50,-3.40), Vector3(-1.46,1.68,-3.36), 54.0],
	[69, Vector3(-2.51,1.53,-.093), Vector3(-2.94,1.57,-.47),
		Vector3(-4.42,1.327,-1.65), Vector3(-4.46,1.43,-1.65), 44.0],
	[72, Vector3(-2.53,1.58,-1.05), Vector3(-3.35,1.538,-2.34),
		Vector3(-3.15,1.415,-4.47), Vector3(-3.15,1.44,-4.47), 46.0],
	[65, Vector3(-.84,1.39,.24), Vector3(-.37,1.42,-.19),
		Vector3(.13,1.364,-1.51), Vector3(.092,1.342,-1.51), 54.0],
	[68, Vector3(4.79,1.435,3.038), Vector3(5.285,1.37,3.177),
		Vector3(5.82,.864,2.216), Vector3(5.816,.864,2.232), 46.0],
	[77, Vector3(3.796,1.704,4.12), Vector3(2.681,1.629,3.055),
		Vector3(-1.98,1.62,-2.618), Vector3(-1.818,1.71,-3.31), 64.0],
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
	film.add_child(load("res://locations/foodcourt/restaurant.tscn").instantiate())
	film.add_child(view)
	view.make_current()
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_MINIMIZED)
	var count := 0
	for segment in SHOTS:
		count += segment[0]
	# Explicit draws keep the subviewport rendering if the window is covered.
	for i in range(-ROLL_IN, count):
		pose(maxi(i,0))
		await process_frame
		view.force_update_transform()
		RenderingServer.force_draw(false, 1.0/30)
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
