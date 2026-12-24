extends SceneTree
## Capture the same camera and material setup used in game.
const VIEWS := [
	["promenade",Vector3(1.3,1.55,23.82),Vector3(-20.129,-2.41,-32.),46.],
	["river",Vector3(-1.68,1.48,11.46),Vector3(-29,2.52,-32),43.],
	["bench",Vector3(.51,1.42,16.3),Vector3(2.48,.67,13.66),51.],
	["reverse",Vector3(-1.81,1.6,-19.8),Vector3(.54,1.,-3),57.],
	["lantern",Vector3(-1.7,1.29,1.88),Vector3(-2.87,.82,-.26),48.],
	["arch",Vector3(.06,1.55,-17.),Vector3(-3.8,3.7,-32.),57.],
	["night",Vector3(2.01,1.48,8.35),Vector3(-10.,.79,-13.),38.],
	["stairs",Vector3(1.,1.62,20.),Vector3(0.,2.15,33.),65.],
	["zenith",Vector3(1.,1.62,23.),Vector3(-2.,8.,19.),65.],
	["bank",Vector3(-2.63,1.63,6.41),Vector3(-25,1.57,6.4),57.]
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
	film.add_child(load("res://locations/embankment/quay.tscn").instantiate())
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
