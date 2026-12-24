extends SceneTree
## Capture the real interior under the gameplay lighting.
const VIEWS := [
	["hall",Vector3(-1.68,1.607,3.55),Vector3(-1.68,1.789,-3.45),60.],
	["entry",Vector3(-.44,1.56,6.36),Vector3(-1.51,1.48,-3.56),51.],
	["right",Vector3(3.43,1.526,5.25),Vector3(-1.59,1.55,-3.3),57.],
	["window",Vector3(-3.80,1.51,5.69),Vector3(-1.29,1.50,-3.40),54.],
	["middle",Vector3(-3.85,1.56,4.91),Vector3(-1.28,1.469,-3.56),55.],
	["front",Vector3(-.25,1.59,6.48),Vector3(-1.616,1.57,-3.56),47.],
	["aisle",Vector3(-3.123,1.54,3.737),Vector3(-1.41,1.69,-3.56),61.],
	["angle",Vector3(-3.87,1.506,3.98),Vector3(-.84,1.697,-3.52),60.],
	["order",Vector3(-2.94,1.574,-1.42),Vector3(-3.15,1.415,-4.47),46.],
	["guest",Vector3(.92,1.535,.355),Vector3(2.22,1.382,-1.15),56.],
	["visitor",Vector3(-2.68,1.55,-.167),Vector3(-4.42,1.327,-1.65),44.],
	["tables",Vector3(-3.64,1.625,-1.044),Vector3(2.65,1.37,4.50),65.],
	["dinner",Vector3(4.979,1.445,3.096),Vector3(5.82,.864,2.216),46.],
	["lunch",Vector3(-4.78,1.57,.832),Vector3(-6.02,.779,-.3),49.],
	["kiosk",Vector3(-.52,1.37,.0),Vector3(.09,1.364,-1.51),54.],
	["pastry",Vector3(-.672,1.572,-2.08),Vector3(-1.41,1.336,-3.66),50.],
	["wide",Vector3(3.796,1.704,4.12),Vector3(-1.98,1.62,-2.618),64.],
]
var film := SubViewport.new()
var view := Camera3D.new()


func _initialize() -> void:
	start.call_deferred()


func start() -> void:
	var args := OS.get_cmdline_user_args()
	var width := 1280 if args.size()==1 else int(args[1])
	film.size = Vector2i(width,roundi(width*9./16.))
	film.msaa_3d = Viewport.MSAA_4X
	film.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(film)
	film.add_child(load("res://locations/foodcourt/restaurant.tscn").instantiate())
	film.add_child(view)
	view.make_current()
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_MINIMIZED)
	for shot in VIEWS:
		view.position = shot[1]
		view.look_at(shot[2])
		view.fov = shot[3]
		view.force_update_transform()
		for i in (12 if shot == VIEWS.front() else 4):
			await process_frame
			RenderingServer.force_draw(false, 1./60.)
		if film.get_texture().get_image().save_png(args[0].path_join(shot[0]+".png")) != OK:
			quit(1)
			return
		print("Saved ",shot[0])
	quit()
