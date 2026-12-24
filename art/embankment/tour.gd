extends SceneTree
## Cinematic camera paths through the playable area, 30 fps.
const ROLL_IN := 12
const SHOTS := [
	[108, Vector3(1.3,1.55,23.82), Vector3(.38,1.49,20.06),
		Vector3(-20.129,-2.41,-32.), Vector3(-15.3,-1.89,-32.), 46.0],
	[75, Vector3(.24,1.31,16.33), Vector3(.74,1.05,15.13),
		Vector3(2.48,.69,13.66),Vector3(2.38,.67,13.75), 50.0],
	[90, Vector3(-1.38,1.42,2.50),Vector3(-1.86,1.20,1.40),
		Vector3(-2.87,.82,-.26),Vector3(-2.92,.94,-1.19), 49.0],
	[99, Vector3(-1.84,1.62,13.),Vector3(-2.76,1.65,11.86),
		Vector3(-37.1,2.42,-32.),Vector3(-23.,2.71,-32.), 42.0],
	[75, Vector3(1.36,1.36,-15.13),Vector3(.28,1.85,-19.65),
		Vector3(-6.34,2.44,-30.42),Vector3(-1.17,4.14,-31.39), 60.0],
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
	film.add_child(load("res://locations/embankment/quay.tscn").instantiate())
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
